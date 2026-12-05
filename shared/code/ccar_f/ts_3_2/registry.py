"""A registry of skills and commands: where each one lives, which name wins, and what is in context.

TEACHING MODEL over an in-memory tree. Documented rules it follows (Claude Code skills documentation, re-verified 2026-11-29;
discrepancy X-02): skills live in an enterprise location, in `~/.claude/skills/`, in `.claude/skills/` and in plugins (a plugin
skill is namespaced, so it never collides); when the same skill name exists at several levels, enterprise beats personal beats
project; a `.claude/commands/` file is the older format and still works, and a skill beats a command file of the same name;
descriptions are in context and a body loads only when the skill is used.

NOT DOCUMENTED (X-02, pending): `~/.claude/commands/`. The guide names it as the personal place for commands; the fetched pages
mention only `~/.claude/skills/`. The model keeps the guide's statement, marks those entries, and reports a clash between a project
command and a personal command as AMBIGUOUS because no source says which wins.

TEACHING CHOICES: a skill's name is its directory name unless `name` is set; a command's name is its file name.
"""
from __future__ import annotations

import posixpath
from dataclasses import dataclass, field

from .frontmatter import split_frontmatter

SKILL_RANK = {"enterprise": 0, "personal": 1, "project": 2}      # lower wins (documented)


@dataclass
class Entry:
    name: str
    kind: str                 # "skill" | "command"
    scope: str                # enterprise | personal | project | plugin
    path: str
    fields: dict
    body: str
    guide_only: bool = False  # true for ~/.claude/commands/: the guide's statement, not found in the fetched pages

    @property
    def description(self) -> str:
        return self.fields.get("description", "")


@dataclass
class Resolution:
    name: str
    winner: Entry | None
    shadowed: list[tuple[Entry, str]] = field(default_factory=list)
    ambiguous: list[Entry] = field(default_factory=list)


def classify(path: str) -> tuple[str, str, str, bool] | None:
    """(name, kind, scope, guide_only) for a path, or None if it is not a skill or command file."""
    parts = path.split("/")
    if parts[0] == "<enterprise>" and parts[1:2] == ["skills"] and path.endswith("/SKILL.md"):
        return parts[-2], "skill", "enterprise", False
    if parts[0].startswith("<plugin:") and path.endswith("/SKILL.md"):
        return f"{parts[0][8:-1]}:{parts[-2]}", "skill", "plugin", False
    scope = "personal" if parts[0] == "~" else "project"
    rest = parts[2:] if scope == "personal" else parts[1:]
    if rest[:1] == ["skills"] and path.endswith("/SKILL.md"):
        return parts[-2], "skill", scope, False
    if rest[:1] == ["commands"] and path.endswith(".md"):
        return posixpath.splitext(parts[-1])[0], "command", scope, scope == "personal"
    return None


def load(world: dict[str, str]) -> list[Entry]:
    entries = []
    for path, text in sorted(world.items()):
        info = classify(path)
        if info is None:
            continue
        name, kind, scope, guide_only = info
        fields, body, _ = split_frontmatter(text)
        if kind == "skill" and "name" in fields:
            name = fields["name"] if scope != "plugin" else f"{name.split(':')[0]}:{fields['name']}"
        entries.append(Entry(name, kind, scope, path, fields, body, guide_only))
    return entries


def resolve(entries: list[Entry]) -> dict[str, Resolution]:
    """Decide the winner for every name. Skills beat commands; among skills the documented level order decides."""
    by_name: dict[str, list[Entry]] = {}
    for e in entries:
        by_name.setdefault(e.name, []).append(e)
    out: dict[str, Resolution] = {}
    for name, group in sorted(by_name.items()):
        skills = sorted((e for e in group if e.kind == "skill"), key=lambda e: SKILL_RANK.get(e.scope, 9))
        commands = [e for e in group if e.kind == "command"]
        res = Resolution(name, None)
        if skills:
            res.winner = skills[0]
            res.shadowed += [(s, f"{s.scope} skill: {skills[0].scope} skill wins") for s in skills[1:]]
            res.shadowed += [(c, f"{c.scope} command file: a skill beats a command file of the same name") for c in commands]
        elif len(commands) == 1:
            res.winner = commands[0]
        else:
            res.ambiguous = commands          # project command against personal command: nothing documented
        out[name] = res
    return out


def context_words(resolved: dict[str, Resolution]) -> tuple[int, int]:
    """(words always in context = descriptions of the winners, words that load only on use = their bodies)."""
    winners = [r.winner for r in resolved.values() if r.winner]
    return (sum(len(w.description.split()) for w in winners), sum(len(w.body.split()) for w in winners))


def shared_with_team(entry: Entry) -> bool:
    """Project files are committed; personal and enterprise ones are not in the repository."""
    return entry.scope == "project"
