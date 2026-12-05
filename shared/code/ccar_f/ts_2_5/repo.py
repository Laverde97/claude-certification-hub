"""An in-memory repository with the six built-in tools as methods, and a call log.

TEACHING MODEL. It reproduces the *selection logic* of Grep (content), Glob (paths), Read, Write and Edit, not the
real tools' output formats. Documented behaviours it follows: Edit needs `old_string` to appear exactly once unless a
longer unique string or `replace_all` is used; Write overwrites the whole file; some models always require a Read
before Edit or Write on an existing file; a read cut short with a `PARTIAL view` notice does not count. Teaching
choices: the read rule demands a *full* read, and the model treats any read of a line range (such as lines 1-4) as
partial, which is an assumption (the documentation says nothing about deliberate offset or limit reads); Glob and
Grep return results in alphabetical order.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field


def glob_to_regex(pattern: str) -> re.Pattern:
    """`**/` matches any directories (including none), `*` matches within one path segment, `?` one character."""
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out += "(?:.*/)?"
            i += 3
        elif pattern[i] == "*":
            out += "[^/]*"
            i += 1
        elif pattern[i] == "?":
            out += "[^/]"
            i += 1
        else:
            out += re.escape(pattern[i])
            i += 1
    return re.compile(out + r"\Z")


@dataclass
class Repo:
    files: dict[str, str]
    read_rule: str = "always"          # "always": Edit/Write on an existing file needs a prior full Read
    log: list[str] = field(default_factory=list)
    _read_full: set[str] = field(default_factory=set)
    chars_read: int = 0

    # ---- discovery tools: they return locations, not whole files ---------------------------------------------
    def glob(self, pattern: str) -> list[str]:
        """Path matching: files whose NAME or PATH fits the pattern. It never looks inside a file.

        Teaching choice: results are sorted alphabetically so outputs are stable. The documented tool sorts by
        modification time and caps the list at 100 files.
        """
        self.log.append(f"Glob {pattern}")
        rx = glob_to_regex(pattern)
        return sorted(p for p in self.files if rx.match(p))

    def grep(self, pattern: str) -> list[tuple[str, int, str]]:
        """Content search: (path, line number, line) for each line matching the regular expression.

        This is the model's equivalent of Grep's `content` output mode (matching lines with file and line number).
        The real tool's default mode, `files_with_matches`, returns paths only, and a `count` mode returns per-file
        counts plus a total; the model does not reproduce those two.
        """
        self.log.append(f"Grep {pattern}")
        rx = re.compile(pattern)
        return [(p, n, line) for p in sorted(self.files) for n, line in enumerate(self.files[p].splitlines(), 1) if rx.search(line)]

    # ---- file tools -------------------------------------------------------------------------------------------
    def read(self, path: str, first: int | None = None, last: int | None = None) -> str:
        """Return the file, or only lines first..last (1-based). Only a read of the whole file counts for the read rule."""
        self.log.append(f"Read {path}" + ("" if first is None else f" lines {first}-{last}"))
        text = self.files[path]
        if first is not None:
            text = "\n".join(text.splitlines()[first - 1:last]) + "\n"
        else:
            self._read_full.add(path)
        self.chars_read += len(text)
        return text

    def _blocked(self, path: str) -> dict | None:
        if self.read_rule == "always" and path in self.files and path not in self._read_full:
            return {"ok": False, "error": "read-required", "hint": f"Read {path} in full before changing it"}
        return None

    def write(self, path: str, content: str) -> dict:
        """Replace the whole file (or create it). Whatever is not in `content` is gone."""
        self.log.append(f"Write {path}")
        if (blocked := self._blocked(path)):
            return blocked
        self.files[path] = content
        return {"ok": True, "lines": len(content.splitlines())}

    def edit(self, path: str, old: str, new: str, replace_all: bool = False) -> dict:
        """Replace `old` by `new`. `old` must occur exactly once, unless replace_all is set."""
        self.log.append(f"Edit {path}")
        if path not in self.files:
            return {"ok": False, "error": "no-such-file"}
        if (blocked := self._blocked(path)):
            return blocked
        count = self.files[path].count(old)
        if count == 0:
            return {"ok": False, "error": "not-found", "hint": "old_string does not appear in the file"}
        if count > 1 and not replace_all:
            return {"ok": False, "error": "not-unique", "matches": count,
                    "hint": "add surrounding text to make it unique, or set replace_all"}
        self.files[path] = self.files[path].replace(old, new)
        return {"ok": True, "replaced": count}
