"""Turn a monolithic CLAUDE.md into topic files under `.claude/rules/`, with the checks that make it safe.

TEACHING MODEL of a refactoring, not a Claude Code feature. Rules without `paths` load at launch, so splitting does
not change what Claude receives; it changes how the team maintains it. The documented size target is under 200 lines
per CLAUDE.md. Which sections stay in the root file (`keep`) and which are personal (`personal`) is a human decision
that the caller passes in: only someone who knows the project can make it.
"""
from __future__ import annotations

import re
from collections import Counter

LIMIT = 200
SECRET = re.compile(r"(?i)\b([A-Za-z0-9_-]*(?:api[_-]?key|token|password|passwd|secret)[A-Za-z0-9_-]*)\s*[:=]\s*['\"]?[^\s'\"]{8,}")


def slug(heading: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", heading.lower()).strip("-")


def parse_sections(text: str) -> tuple[list[str], list[tuple[str, list[str]]]]:
    """(lines before the first `## `, [(heading, body lines)])."""
    pre: list[str] = []
    sections: list[tuple[str, list[str]]] = []
    for line in text.splitlines():
        if line.startswith("## "):
            sections.append((line[3:].strip(), []))
        elif sections:
            sections[-1][1].append(line)
        else:
            pre.append(line)
    return pre, sections


def split_monolith(text: str, keep: tuple[str, ...] = (), personal: tuple[str, ...] = ()) -> dict:
    pre, sections = parse_sections(text)
    root = list(pre)
    files: dict[str, str] = {}
    personal_lines: list[str] = []
    for heading, body in sections:
        if heading in personal:
            personal_lines += [f"# {heading}"] + body
        elif heading in keep:
            root += [f"## {heading}"] + body
        else:
            files[f".claude/rules/{slug(heading)}.md"] = "\n".join([f"# {heading}"] + body).rstrip("\n") + "\n"
    names = ", ".join(sorted(p.rsplit("/", 1)[1] for p in files))
    root += ["## Topic rules", f"Topic files live in .claude/rules/: {names}."]
    files = {"CLAUDE.md": "\n".join(root).rstrip("\n") + "\n", **files}
    return {"files": files, "personal": "\n".join(personal_lines).rstrip("\n") + "\n" if personal_lines else ""}


def content_lines(text: str) -> Counter:
    """Non-blank lines other than headings, counted with multiplicity."""
    return Counter(l for l in text.splitlines() if l.strip() and not l.lstrip().startswith("#"))


def check_split(original: str, result: dict) -> dict:
    """Every original content line must appear in exactly one output (a topic file, the root file or the personal part)."""
    out = Counter()
    for t in [*result["files"].values(), result["personal"]]:
        out += content_lines(t)
    before = content_lines(original)
    return {
        "lost": sorted((before - out).elements()),
        "added": sorted((out - before).elements()),
        "sizes": {p: len(t.splitlines()) for p, t in result["files"].items()},
        "over_limit": sorted(p for p, t in result["files"].items() if len(t.splitlines()) >= LIMIT),
    }


def lint_secrets(files: dict[str, str]) -> list[tuple[str, int, str]]:
    """(path, line, the name that was assigned): the value is never echoed."""
    hits = []
    for path, text in sorted(files.items()):
        for n, line in enumerate(text.splitlines(), 1):
            m = SECRET.search(line)
            if m:
                hits.append((path, n, m.group(1)))
    return hits
