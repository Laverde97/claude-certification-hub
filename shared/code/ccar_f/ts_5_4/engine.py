"""A teaching model of exploring a codebase with a limited context window. Deterministic, offline.

What is simulated, and what is not
- A context window holds items (tool outputs, reports, notes). Size is counted in words, not tokens.
- A fact can be cited only while an item that carries it is still in the window. When the window overflows,
  the oldest items are dropped. Real models degrade gradually and real products compact; this model keeps only the
  consequence that matters for design: specifics that are no longer in front of the agent are replaced by generic
  statements about "typical patterns".
- Nothing here calls a model. Subagents, notes and manifests are plain functions and dictionaries.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field

from .world import World, Question, entity_of, grep, rank_files, words

FACT = re.compile(r"[\w/]+\.(?:py|log)::\w+")


def facts_in(text: str) -> tuple[str, ...]:
    return tuple(dict.fromkeys(FACT.findall(text)))


class ContextOverflow(Exception):
    pass


class Crash(Exception):
    pass


@dataclass
class Item:
    kind: str
    label: str
    text: str
    pinned: bool = False

    @property
    def words(self) -> int:
        return words(self.text)


class Context:
    """A bounded window. Oldest unpinned items are dropped first."""

    def __init__(self, name: str, limit: int) -> None:
        self.name, self.limit = name, limit
        self.items: list[Item] = []
        self.dropped: list[str] = []
        self.demand = 0        # the most words the window would have held without dropping anything
        self.total_added = 0   # every word that ever entered: the volume of output this context had to read

    @property
    def words(self) -> int:
        return sum(i.words for i in self.items)

    @property
    def facts(self) -> tuple[str, ...]:
        return tuple(dict.fromkeys(f for i in self.items for f in facts_in(i.text)))

    def add(self, kind: str, label: str, text: str, pinned: bool = False) -> None:
        item = Item(kind, label, text, pinned)
        fixed = sum(i.words for i in self.items if i.pinned)
        if item.words + fixed > self.limit:
            raise ContextOverflow(f"{label}: {item.words} words do not fit a window of {self.limit} (pinned {fixed})")
        self.items.append(item)
        self.total_added += item.words
        self.demand = max(self.demand, self.words)
        while self.words > self.limit:
            victim = next(i for i in self.items if not i.pinned)
            self.items.remove(victim)
            self.dropped.append(victim.label)


def tool_grep(ctx: Context, world: World, terms: tuple[str, ...]) -> list[tuple[str, int, str]]:
    hits = grep(world, terms)
    text = "\n".join(f"{p}:{n}:{line}" for p, n, line in hits) or "(no matches)"
    ctx.add("grep", "grep " + "|".join(terms), text)
    return hits


def tool_read(ctx: Context, world: World, path: str) -> str:
    key = f"{path}::{entity_of(world.files[path])}"
    ctx.add("read", path, f"# {key}\n{world.files[path]}")
    return key


def finding_line(world: World, key: str) -> str:
    path = key.split("::")[0]
    doc = world.files[path].splitlines()[1].split("# ", 1)[1]
    return f"{key} -- {doc}"


def answer(ctx: Context, q: Question) -> tuple[str, str]:
    """A specific answer only while the finding is in the window; otherwise a generic one."""
    if q.key in ctx.facts:
        return "specific", q.key
    return "generic", f"usual layout for {q.topic}: a service class"


# ---- subagents --------------------------------------------------------------------------------------------------

@dataclass
class Report:
    qid: str
    key: str | None
    text: str
    words_read: int      # everything the subagent read in its own window
    demand: int


def investigate(world: World, q: Question, ctx: Context) -> str:
    top = rank_files(world, q.terms)[0]
    tool_grep(ctx, world, q.terms)
    return tool_read(ctx, world, top)


def run_subagent(world: World, q: Question, *, tell_what_to_find: bool = True, unbounded: bool = False, limit: int = 1500) -> Report:
    """A fresh window. Only the prompt crosses in; only the final message crosses back."""
    prompt = f"Task: {q.text} Report one line: path::Entity -- what it does." if tell_what_to_find else "Task: look into the thing we were discussing."
    ctx = Context("subagent", limit)
    ctx.add("prompt", "task", prompt, pinned=True)
    if not tell_what_to_find:
        return Report(q.qid, None, "NO FINDING: the prompt did not say what to look for", ctx.total_added, ctx.demand)
    key = investigate(world, q, ctx)
    line = finding_line(world, key)
    text = line if not unbounded else "\n".join(i.text for i in ctx.items[1:]) + "\n" + line
    return Report(q.qid, key, text, ctx.total_added, ctx.demand)


def run_subagent_batch(world: World, qs: list[Question], limit: int = 700) -> tuple[int, int]:
    """One subagent window asked several questions in turn. Returns (specific answers, words read)."""
    ctx = Context("subagent", limit)
    ctx.add("prompt", "task", "Task: answer each question in turn, one line each.", pinned=True)
    for q in qs:
        investigate(world, q, ctx)
    return sum(1 for q in qs if answer(ctx, q)[0] == "specific"), ctx.total_added


# ---- notes (a scratchpad file) ----------------------------------------------------------------------------------

class Workspace:
    """Files held in memory. Survives the context window, and in a real system the process too."""

    def __init__(self) -> None:
        self.files: dict[str, str] = {}

    def read(self, path: str) -> str:
        return self.files[path]

    def append(self, path: str, text: str) -> None:
        self.files[path] = self.files.get(path, "") + text + "\n"

    def write(self, path: str, text: str, crash_after: int | None = None) -> None:
        if crash_after is not None:
            self.files[path] = text[:crash_after]
            raise Crash(f"crashed while writing {path}")
        self.files[path] = text

    def write_atomic(self, path: str, text: str, crash_after: int | None = None) -> None:
        tmp = path + ".tmp"
        self.write(tmp, text, crash_after)      # a crash here leaves only the temporary file
        self.files[path] = self.files.pop(tmp)  # the rename is the commit point


def notes_entry(world: World, key: str) -> dict:
    """A notes entry as it is written: where, and what the code looked like when it was read."""
    return {"key": key, "revision": world.version, "hash": source_hash(world, key)}


def symbol_exists(world: World, key: str) -> bool:
    path, name = key.split("::")
    return path in world.files and entity_of(world.files[path]) == name


def cite_from_notes(world: World, entry: dict, check_revision: bool) -> tuple[str, str]:
    """Cite an entry in a design note. With the check, a changed file sends the agent back to the source."""
    if check_revision and entry["hash"] != source_hash(world, entry["key"]):
        path = entry["key"].split("::")[0]
        return "recheck", f"{path}::{entity_of(world.files[path])}"
    return "as written", entry["key"]


@dataclass
class Run:
    label: str
    answers: list[tuple[str, str, str]] = field(default_factory=list)
    main_demand: int = 0
    main_final: int = 0
    dropped: int = 0
    read_words: int = 0
    subagent_words: int = 0
    notes_words: int = 0
    note: str = ""

    @property
    def specific(self) -> int:
        return sum(1 for _, kind, _ in self.answers if kind == "specific")


def compact(ctx: Context, focus: tuple[str, ...] | None = None) -> None:
    """Replace the window's unpinned items with a summary that stays pinned. Without a focus it keeps no findings."""
    old = [i for i in ctx.items if not i.pinned]
    all_facts = [f for i in old for f in facts_in(i.text)]
    kept = [f for f in dict.fromkeys(all_facts) if focus and any(t in f for t in focus)]
    areas = sorted({f.split("/")[0] for f in all_facts})
    text = f"Summary: {len(old)} earlier tool results condensed; areas touched: {', '.join(areas) or 'none'}."
    if kept:
        text += " Kept: " + " ".join(kept)
    ctx.items = [i for i in ctx.items if i.pinned]
    ctx.add("summary", "compact summary", text, pinned=True)


def explore(world: World, *, delegate: bool = False, unbounded: bool = False, notes: str | None = None, read_notes: bool = False,
            limit: int = 700, compact_after: str | None = None, focus: tuple[str, ...] | None = None, label: str = "") -> Run:
    """Answer every question of the world with one main window; return what could still be cited at the end."""
    main = Context("main", limit)
    main.add("task", "task", "Task: answer every question about the codebase.", pinned=True)
    ws = Workspace()
    run = Run(label)
    for q in world.questions:
        if delegate:
            rep = run_subagent(world, q, unbounded=unbounded)
            run.subagent_words += rep.words_read
            key, text = rep.key, rep.text
            try:
                main.add("report", q.qid, text)
            except ContextOverflow as err:
                run.note = str(err)
        else:
            key = investigate(world, q, main)
            text = finding_line(world, key)
        if notes == "concise":
            ws.append("notes.md", f"{q.qid}: {text}")
        elif notes == "dump":
            ws.append("notes.md", f"{key}\n{world.files[key.split('::')[0]]}")
        if compact_after == q.qid:
            compact(main, focus)
    if notes:
        run.notes_words = words(ws.files["notes.md"])
    if read_notes and notes:
        try:
            main.add("notes", "notes.md", ws.read("notes.md"))
        except ContextOverflow as err:
            run.note = str(err)
    run.answers = [(q.qid, *answer(main, q)) for q in world.questions]
    run.main_demand, run.main_final, run.dropped = main.demand, main.words, len(main.dropped)
    run.read_words = main.total_added
    return run


# ---- phases, manifests and resuming -----------------------------------------------------------------------------

def phase_one(world: World) -> tuple[str, str, int]:
    """Survey every area. Returns (concise map, raw transcript, words read)."""
    ctx = Context("survey", 5000)
    ctx.add("prompt", "task", "Task: survey every area and name its main entity.", pinned=True)
    lines = []
    for area, (terms, key) in world.areas.items():
        hits = tool_grep(ctx, world, terms)
        for path in dict.fromkeys(p for p, _, _ in hits):
            tool_read(ctx, world, path)
        lines.append(f"{area}: {key}")
    transcript = "\n".join(i.text for i in ctx.items[1:])
    return "Map of the codebase.\n" + "\n".join(lines), transcript, ctx.total_added


@dataclass
class Trace:
    area: str
    key: str
    callers: list[str]
    words_read: int
    reads: int


def trace_area(world: World, area: str, brief: str = "", limit: int = 5000) -> Trace:
    """Find which other files mention the area's main entity. A brief that names the entity skips discovery."""
    terms, key = world.areas[area]
    ctx = Context("trace", limit)
    ctx.add("prompt", "task", f"Task: list the files that mention the main entity of area {area}. {brief}", pinned=True)
    reads = 0
    if key not in facts_in(brief):
        hits = tool_grep(ctx, world, terms)
        for path in dict.fromkeys(p for p, _, _ in hits):
            tool_read(ctx, world, path)
            reads += 1
        key = f"{rank_files(world, terms)[0]}::{entity_of(world.files[rank_files(world, terms)[0]])}"
    path, name = key.split("::")
    hits = tool_grep(ctx, world, (name,))
    callers = sorted({p for p, _, _ in hits if p != path})
    return Trace(area, key, callers, ctx.total_added, reads)


def consume_brief(world: World, brief: str) -> list[tuple[str, str]]:
    """What the next agent does with each brief line of the form `<label>: <path::Entity> -- <term>`.

    A line labelled `suspected` is checked against the source before it is repeated; a line labelled
    `verified` (or carrying no label at all) is repeated as a fact."""
    out = []
    for line in brief.splitlines():
        label, sep, rest = line.partition(": ")
        if not sep:
            label, rest = "", line
        key, _, term = rest.partition(" -- ")
        if label == "suspected":
            path = key.split("::")[0]
            doc = world.files[path].splitlines()[1]
            out.append(("confirmed" if term in doc else "rejected", f"{key} -- {term}"))
        else:
            out.append(("repeated as fact", f"{key} -- {term}"))
    return out


def source_hash(world: World, key: str) -> str:
    return hashlib.sha256(world.files[key.split("::")[0]].encode()).hexdigest()[:8]


def coordinator_run(world: World, ws: Workspace, *, resume: bool, validate: bool = False, atomic: bool = True,
                    crash_after: str | None = None, tear_manifest_after: str | None = None,
                    manifest_first: bool = False, tear_state_of: str | None = None, trust_manifest: bool = False) -> dict:
    """Run one trace per area, saving each agent's state and a manifest. With resume=True, load the manifest first."""
    manifest = {"version": world.version, "agents": {}}
    out = {"results": {}, "reran": [], "reused": [], "lost": [], "words": 0, "status": "complete", "note": ""}
    if resume and "manifest.json" in ws.files:
        try:
            manifest = json.loads(ws.read("manifest.json"))
        except ValueError:
            out.update(status="cannot resume", note="manifest.json is not valid JSON")
            return out
    save = ws.write_atomic if atomic else ws.write
    for area in world.areas:
        entry = manifest["agents"].get(area)
        if resume and entry and entry["status"] == "done":
            try:
                state = json.loads(ws.read(entry["state"]))
                fresh = (not validate) or state["hash"] == source_hash(world, state["key"])
            except (ValueError, KeyError):
                fresh = False
                if trust_manifest:        # the defect: believe "done" without looking at the state
                    out["lost"].append(area)
                    out["results"][area] = None
                    continue
            if fresh:
                out["results"][area] = state["key"]
                out["reused"].append(area)
                continue
        trace = trace_area(world, area)
        out["words"] += trace.words_read
        out["reran"].append(area)
        if crash_after == area:
            raise Crash(f"crashed after the {area} agent finished and before its state was saved")
        state_path = f"state/{area}.json"
        state = json.dumps({"area": area, "key": trace.key, "callers": trace.callers, "hash": source_hash(world, trace.key)})
        manifest["agents"][area] = {"state": state_path, "status": "done"}
        tear = 25 if tear_manifest_after == area else None
        if manifest_first:                # the defect: "done" is recorded before the state exists
            save("manifest.json", json.dumps(manifest), crash_after=tear)
            save(state_path, state, crash_after=20 if tear_state_of == area else None)
        else:
            save(state_path, state, crash_after=20 if tear_state_of == area else None)
            save("manifest.json", json.dumps(manifest), crash_after=tear)
        out["results"][area] = trace.key
    return out
