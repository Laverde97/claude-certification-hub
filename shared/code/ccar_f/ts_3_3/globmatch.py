"""A small glob matcher for the `paths` patterns of a rule file.

TEACHING MODEL, not Claude Code's matcher. Documented (D-12, X-05, verbatim "Path-specific rules", 2026-11-29): `paths` holds glob
patterns relative to the rule's base directory (for a project rule, the directory that contains the `.claude` folder); `*.md` matches
`.md` files anywhere under the base; `/*.md` matches only directly in the base; `src/components/*.tsx` matches only directly in that
folder, not in subfolders; brace expansion such as `src/**/*.{ts,tsx}` is supported, with a budget of 1,000 expanded patterns, past
which the braces are literal and match no files. The guide's examples are `terraform/**/*` and `**/*.test.tsx`.

TEACHING CHOICES (inferences or details the pages do not state):
* paths are project-relative, written with `/`, and the base is the project root;
* `*` matches any run of characters inside one path segment and never crosses `/` (inferred from the `src/components/*.tsx` row); `?` matches one character;
* `**` as a whole segment matches zero or more directories, so `**/*.test.tsx` also matches a file at the root;
* a pattern containing a `/` elsewhere than at the start is anchored at the base (`terraform/**/*` does not match `infra/terraform/main.tf`);
* `./src/**` is not normalised and matches nothing; classes such as `[ab]` and negation are not supported.
"""
from __future__ import annotations

import re


def _find_close(text: str, start: int) -> int:
    """Index of the brace that closes the one opened at `start`, or -1."""
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return i
    return -1


def _split_top(body: str) -> list[str]:
    parts, depth, cur = [], 0, ""
    for ch in body:
        if ch == "," and depth == 0:
            parts.append(cur)
            cur = ""
            continue
        depth += (ch == "{") - (ch == "}")
        cur += ch
    return parts + [cur]


BRACE_BUDGET = 1000


def expand_braces(pattern: str) -> list[str]:
    """`a.{ts,tsx}` -> ['a.ts', 'a.tsx']. Nested braces work; an unbalanced `{` stays literal; past the documented budget of
    1,000 expanded patterns the braces stay literal and match no files."""
    out = _expand(pattern)
    return out if len(out) <= BRACE_BUDGET else [pattern]


def _expand(pattern: str) -> list[str]:
    start = pattern.find("{")
    if start == -1:
        return [pattern]
    end = _find_close(pattern, start)
    if end == -1:
        return [pattern]
    head, tail = pattern[:start], pattern[end + 1:]
    out: list[str] = []
    for alt in _split_top(pattern[start + 1:end]):
        out.extend(_expand(head + alt + tail))
    return out


def _segment(seg: str) -> str:
    if seg == "*":
        return "[^/]+"
    out = ""
    for ch in seg:
        out += "[^/]*" if ch == "*" else "[^/]" if ch == "?" else re.escape(ch)
    return out


def _to_regex(single: str) -> re.Pattern:
    if single.startswith("/"):
        single = single[1:]            # a leading / anchors the pattern to the base (documented)
    elif "/" not in single:
        single = "**/" + single        # no slash: matches anywhere under the base (documented)
    segs = single.split("/")
    rx = ""
    for i, seg in enumerate(segs):
        last = i == len(segs) - 1
        if seg == "**":
            rx += ".+" if last else "(?:[^/]+/)*"
        else:
            rx += _segment(seg) + ("" if last else "/")
    return re.compile(rf"^{rx}$")


def matches(pattern: str, path: str) -> bool:
    """Does `pattern` (braces allowed) match the project-relative file `path`?"""
    return any(_to_regex(p).match(path) for p in expand_braces(pattern))


def matches_any(patterns: list[str], path: str) -> bool:
    return any(matches(p, path) for p in patterns)
