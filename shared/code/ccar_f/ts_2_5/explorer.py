"""Incremental exploration: Grep for entry points, Read only the files that matter, follow wrappers by name.

Also the baseline: read every file first. Both use the same line-level parsing, so their answers can be compared.
Simplifications (TEACHING MODEL): Python-looking sources, top-level `def`, `import x as y`, no dynamic dispatch.
"""
from __future__ import annotations

import re

from .repo import Repo

CODE = (".py",)


def enclosing_def(text: str, lineno: int) -> str:
    """Name of the nearest `def` above a 1-based line, or '<module>' for module-level code."""
    for line in reversed(text.splitlines()[:lineno]):
        m = re.match(r"def (\w+)\(", line)
        if m:
            return m.group(1)
    return "<module>"


def exported_names(text: str) -> list[str]:
    """Names a module offers to others: top-level defs and classes, `__all__`, and `import ... as alias` names."""
    names = re.findall(r"^(?:def|class) (\w+)", text, re.M)
    listed = re.search(r"__all__\s*=\s*\[(.*?)\]", text, re.S)
    if listed:
        names += re.findall(r"'(\w+)'", listed.group(1))
    names += re.findall(r"import \w+ as (\w+)", text)
    return sorted(set(names))


def _callers_in(text: str, path: str, name: str) -> tuple[list[str], list[str]]:
    """(callers, new_names): functions in this file that call `name`, and the aliases this file introduces."""
    aliases = re.findall(rf"import {name} as (\w+)", text)
    callers = []
    for n, line in enumerate(text.splitlines(), 1):
        if re.search(rf"\b{name}\(", line) and not re.match(r"\s*def ", line):
            callers.append(f"{path}::{enclosing_def(text, n)}")
    return callers, aliases


def trace_callers(repo: Repo, func: str) -> dict:
    """Find every caller of `func`, following aliases and wrapper functions. Reads only files that a search hit."""
    names, queue, found, searched = {func}, [func], [], []
    reads: dict[str, str] = {}
    while queue:
        name = queue.pop(0)
        searched.append(name)
        for path in sorted({p for p, _, _ in repo.grep(rf"\b{name}\b") if p.endswith(CODE)}):
            if path not in reads:
                reads[path] = repo.read(path)
            callers, aliases = _callers_in(reads[path], path, name)
            for new in aliases + [c.split("::")[1] for c in callers]:
                if new != "<module>" and new not in names:
                    names.add(new)
                    queue.append(new)
            found += [c for c in callers if c not in found]
    return {"callers": sorted(found), "names_searched": searched, "files_read": sorted(reads),
            "tool_calls": len(repo.log), "chars_read": repo.chars_read}


def read_everything(repo: Repo, func: str) -> dict:
    """Baseline: read every code file, then look for callers by name until nothing new appears."""
    texts = {p: repo.read(p) for p in sorted(repo.files) if p.endswith(CODE)}
    names, queue, found = {func}, [func], []
    while queue:
        name = queue.pop(0)
        for path, text in texts.items():
            callers, aliases = _callers_in(text, path, name)
            for new in aliases + [c.split("::")[1] for c in callers]:
                if new != "<module>" and new not in names:
                    names.add(new)
                    queue.append(new)
            found += [c for c in callers if c not in found]
    return {"callers": sorted(found), "files_read": sorted(texts), "tool_calls": len(repo.log), "chars_read": repo.chars_read}


def naive_callers(repo: Repo, func: str) -> list[str]:
    """One Grep for the original name only: the anti-pattern the wrapper skill corrects."""
    out = []
    for path, n, line in repo.grep(rf"\b{func}\(") :
        if not re.match(r"\s*def ", line):
            out.append(f"{path}::{enclosing_def(repo.files[path], n)}")
    return sorted(set(out))
