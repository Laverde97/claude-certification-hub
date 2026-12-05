"""A loaded-files report in the style of `/memory`, and the diagnosis of "a teammate does not get the rule".

TEACHING MODEL of the idea behind `/memory`. The documentation says `/memory` lists the locations of memory files
across user and project scopes and opens a selected file in the editor; it does not describe a report of what the
session loaded. This report, its columns and its "why loaded" text are this unit's own. What is shared through version control is decided by the
location of the file, not by who wrote it: project files are in the repository, user files and `CLAUDE.local.md`
are not.
"""
from __future__ import annotations

import re

from .memory import SHARING, Memory, scope_of

LOCAL_NAME = "CLAUDE.local.md"


def person_view(tracked: dict[str, str], user: str | None = None, local: str | None = None, managed: str | None = None,
                launch: str = "", approved_external=frozenset()) -> Memory:
    """What one person's session sees: the clone (tracked files only) plus their own personal files."""
    files = {p: t for p, t in tracked.items() if scope_of(p) != "local"}   # CLAUDE.local.md is meant to be in .gitignore, so a clone does not have it
    if user is not None:
        files["~/.claude/CLAUDE.md"] = user
    if local is not None:
        files[LOCAL_NAME] = local
    if managed is not None:
        files["<managed>/CLAUDE.md"] = managed
    return Memory(files, launch=launch, approved_external=frozenset(approved_external))


def loaded_report(mem: Memory, title: str = "memory") -> list[str]:
    out = [f"{title}: launch directory {mem.launch or '(project root)'}", f"  {'scope':8} {'path':36} {'lines':>5}  why loaded -> who gets it"]
    for item in mem.loaded:
        out.append(f"  {item.scope:8} {item.path:36} {item.lines:5}  {item.why} -> {SHARING[item.scope]}")
    rest = mem.not_loaded()
    if rest:
        out.append("  not loaded:")
        out.extend(f"    {path}: {why}" for path, why in rest)
    return out


def diagnose_missing_rule(snippet: str, views: dict[str, Memory]) -> dict:
    """Who has a rule in their loaded memory, which file supplies it, and what that says about where it lives."""
    rows = {}
    for name, mem in views.items():
        sources = mem.sources_of(snippet)
        rows[name] = {"gets_it": bool(sources), "from": [(s.path, s.scope) for s in sources]}
    have = [n for n, r in rows.items() if r["gets_it"]]
    lack = [n for n, r in rows.items() if not r["gets_it"]]
    private = sorted({p for n in have for p, sc in rows[n]["from"] if sc in ("user", "local")})
    if not lack:
        verdict = "everyone gets the rule"
    elif private and not any(sc in ("project", "managed") for n in have for _, sc in rows[n]["from"]):
        verdict = (f"the rule is only in {private}: personal files are not in the repository, so {lack} never receive it; "
                   "move it to the project CLAUDE.md or a file under .claude/rules/")
    elif have:
        verdict = f"{lack} lack the rule although {have} have it: compare the two reports for the file that differs"
    else:
        verdict = "nobody loads the rule: look in the 'not loaded' list for the file that holds it"
    return {"rows": rows, "verdict": verdict}


_DIRECTIVE = re.compile(r"^\s*[-*]?\s*(always|never)\s+(.+?)[.\s]*$", re.I)


def find_conflicts(mem: Memory) -> list[dict]:
    """Directives with the same wording that say Always in one file and Never in another. Exact wording only."""
    seen: dict[str, dict[str, list[str]]] = {}
    for item in mem.loaded:
        for line in item.text.splitlines():
            m = _DIRECTIVE.match(line)
            if m:
                seen.setdefault(m.group(2).lower(), {"always": [], "never": []})[m.group(1).lower()].append(f"{item.path} ({item.scope})")
    return [{"subject": s, **d} for s, d in sorted(seen.items()) if d["always"] and d["never"]]
