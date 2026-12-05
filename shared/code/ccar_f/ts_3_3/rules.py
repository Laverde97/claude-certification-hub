"""Rule files and a loader that reports what is in context after each file the session touches.

Documented (D-12, X-05, re-verified 2026-11-29): rule files are discovered recursively under `.claude/rules/`; `paths` is the only
frontmatter field read from a rule and takes a YAML list of glob patterns or a comma-separated string, any other field is ignored without an
error, and frontmatter whose YAML does not parse is ignored, so the rule loads as if it had no `paths` (verbatim, 2026-11-29); a rule without `paths` loads at launch with the same
priority as `.claude/CLAUDE.md`; a path-scoped rule loads when Claude reads, writes or edits a matching file, or reads it through Bash (`cat`, `head`); a CLAUDE.md in a
subdirectory loads when Claude touches a file in that directory. The guide words this as "when editing matching files".

TEACHING CHOICES: the small frontmatter parser (scalars, flat lists, inline lists; not YAML); the lint rules and the near-miss
spellings; a comma-separated string is split on commas outside braces; what counts as unparseable (a line that is neither `key:`, `- item`, a comment nor blank, an unclosed quote or bracket) is a teaching approximation of YAML; "stays loaded for the rest of the session" once a file
has loaded; ancestors of a touched file are checked outermost first; the token estimate is characters divided by four, rounded up.
"""
from __future__ import annotations

import difflib
import re
from dataclasses import dataclass, field

from .globmatch import _split_top, expand_braces, matches_any

ACTIONS = ("read", "write", "edit", "bash-read")      # bash-read: a shell read such as cat or head (documented)
KNOWN_KEYS = ("paths",)
SYNONYMS = {"glob", "globs", "pattern", "patterns", "files", "applies-to", "applyto", "path-scope"}


def estimate_tokens(text: str) -> int:
    return -(-len(text) // 4)


@dataclass
class Finding:
    level: str      # error | warning | info
    field: str
    message: str


@dataclass
class Rule:
    path: str
    fields: dict
    paths: list[str] | None      # None: no usable `paths`, so the rule loads at launch
    body: str
    ignored_keys: list[str] = field(default_factory=list)
    scalar_paths: bool = False
    unparseable: bool = False

    @property
    def name(self) -> str:
        return self.path


def _unquote(s: str) -> str:
    s = s.strip()
    return s[1:-1] if len(s) >= 2 and s[0] == s[-1] and s[0] in "\"'" else s


def _bad_yaml(ln: str) -> bool:
    """Teaching approximation of "this line does not parse as YAML"."""
    if not ln.strip() or ln.lstrip().startswith("#") or re.match(r"^\s+-\s+", ln) or "\t" in ln:
        return "\t" in ln
    m = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", ln)
    if not m:
        return True
    val = m.group(2).strip()
    return (val.startswith("[") and not val.endswith("]")) or (val[:1] in "\"'" and len(val) > 0 and val[-1:] != val[:1]) or (len(val) == 1 and val in "\"'")


def parse_rule(path: str, text: str) -> Rule:
    """Split frontmatter from body and read the `paths` list."""
    lines = text.split("\n")
    if lines[0].strip() != "---" or "---" not in [ln.strip() for ln in lines[1:]]:
        return Rule(path, {}, None, text)
    end = [i for i, ln in enumerate(lines[1:], 1) if ln.strip() == "---"][0]
    fields: dict = {}
    key = None
    for ln in lines[1:end]:
        if _bad_yaml(ln):
            return Rule(path, {}, None, "\n".join(lines[end + 1:]), [], False, True)
        item = re.match(r"^\s+-\s+(.*)$", ln)
        if item and key:
            fields.setdefault(key, [])
            if isinstance(fields[key], list):
                fields[key].append(_unquote(item.group(1)))
            continue
        m = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", ln)
        if not m:
            continue
        key, val = m.group(1), m.group(2).strip()
        if val == "":
            fields[key] = []
        elif val.startswith("[") and val.endswith("]"):
            fields[key] = [_unquote(v) for v in val[1:-1].split(",") if v.strip()]
        else:
            fields[key] = _unquote(val)
    body = "\n".join(lines[end + 1:])
    raw = fields.get("paths")
    scalar = isinstance(raw, str)
    paths = [p.strip() for p in _split_top(raw) if p.strip()] if scalar else (raw if raw else None)
    return Rule(path, fields, paths, body, [k for k in fields if k not in KNOWN_KEYS], scalar)


def lint(rule: Rule) -> list[Finding]:
    out: list[Finding] = []
    if rule.unparseable:
        out.append(Finding("error", "frontmatter", "the frontmatter does not parse as YAML, so it is ignored and the rule has no `paths`: it loads at launch in every session"))
    for k in rule.ignored_keys:
        near = difflib.get_close_matches(k, KNOWN_KEYS, cutoff=0.6)
        hint = f" Did you mean `{near[0]}`?" if near else (" Did you mean `paths`?" if k.lower() in SYNONYMS else "")
        extra = " With no `paths`, this rule loads at launch in every session." if rule.paths is None else ""
        out.append(Finding("error", k, f"`{k}` is not read: only `paths` is.{hint}{extra}"))
    if "paths" in rule.fields and rule.fields["paths"] == []:
        out.append(Finding("warning", "paths", "`paths` is empty, so the rule has no path scope and loads at launch"))
    for p in rule.paths or []:
        if p.startswith("./"):
            out.append(Finding("warning", "paths", f"`{p}` starts with `./`: patterns are matched against project-relative paths with no prefix (teaching choice)"))
        if p.count("{") != p.count("}"):
            out.append(Finding("error", "paths", f"`{p}` has an unbalanced brace, so it is read as literal text and matches no real file"))
    if rule.paths is None and not rule.ignored_keys and not rule.unparseable and "paths" not in rule.fields:
        out.append(Finding("info", "paths", "no `paths`: this rule loads at launch, like the main CLAUDE.md"))
    return out


def applies(rule: Rule, path: str) -> bool:
    """Is this rule in context after Claude touches `path`? (Unscoped rules are always in context.)"""
    return rule.paths is None or matches_any(rule.paths, path)


@dataclass
class Loaded:
    path: str
    kind: str       # CLAUDE.md | rule | rule (path-scoped) | subdirectory CLAUDE.md
    tokens: int
    trigger: str


class Session:
    """Memory loaded so far in one session over a synthetic tree (a dict of path -> text)."""

    def __init__(self, files: dict[str, str]):
        self.files = files
        self.rules = {p: parse_rule(p, t) for p, t in files.items() if p.startswith(".claude/rules/") and p.endswith(".md")}
        self.loaded: list[Loaded] = []

    def _has(self, path: str) -> bool:
        return any(x.path == path for x in self.loaded)

    def _add(self, path: str, kind: str, text: str, trigger: str) -> Loaded:
        item = Loaded(path, kind, estimate_tokens(text), trigger)
        self.loaded.append(item)
        return item

    def launch(self) -> list[Loaded]:
        new: list[Loaded] = []
        if "CLAUDE.md" in self.files:
            new.append(self._add("CLAUDE.md", "CLAUDE.md", self.files["CLAUDE.md"], "launch"))
        for p, r in sorted(self.rules.items()):
            if r.paths is None:
                new.append(self._add(p, "rule", r.body, "launch (no paths)"))
        return new

    def touch(self, action: str, path: str) -> list[Loaded]:
        """Claude reads, writes or edits `path` (or reads it through Bash): load what it newly matches."""
        if action not in ACTIONS:
            raise ValueError(f"action must be one of {ACTIONS}")
        new: list[Loaded] = []
        parts = path.split("/")[:-1]
        for i in range(1, len(parts) + 1):
            sub = "/".join(parts[:i]) + "/CLAUDE.md"
            if sub in self.files and not self._has(sub):
                new.append(self._add(sub, "subdirectory CLAUDE.md", self.files[sub], f"{action} {path}"))
        for p, r in sorted(self.rules.items()):
            if r.paths is not None and not self._has(p) and applies(r, path):
                new.append(self._add(p, "rule (path-scoped)", r.body, f"{action} {path}"))
        return new

    def total(self) -> int:
        return sum(x.tokens for x in self.loaded)

    def has_text(self, marker: str) -> bool:
        return any(marker in (self.rules[x.path].body if x.path in self.rules else self.files[x.path]) for x in self.loaded)


def monolith_tokens(files: dict[str, str]) -> int:
    """Everything in one always-loaded file: every CLAUDE.md and every rule body."""
    total = 0
    for p, t in files.items():
        if p.endswith("CLAUDE.md"):
            total += estimate_tokens(t)
        elif p.startswith(".claude/rules/") and p.endswith(".md"):
            total += estimate_tokens(parse_rule(p, t).body)
    return total


def brace_alternatives(patterns: list[str]) -> list[str]:
    return [alt for p in patterns for alt in expand_braces(p)]
