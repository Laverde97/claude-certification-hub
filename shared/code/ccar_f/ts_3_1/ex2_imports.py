"""Example 2 — `@` imports: relative paths, the four-hop limit, code spans and blocks, external files and cycles.

Run: python3 -m ccar_f.ts_3_1.ex2_imports
"""
from __future__ import annotations

import sys

from .fixtures import IMPORT_LAB, IMPORT_LAB_LOOP, TRACKED
from .memory import MAX_HOPS, Memory, find_imports, resolve
from .report import person_view


def main(argv: list[str]) -> None:
    print("== what counts as an import in the lab's CLAUDE.md (line, reference)")
    print(f"  {find_imports(IMPORT_LAB['CLAUDE.md'])}")
    print("== resolved relative to the importing file")
    for importer, ref in [("packages/api/CLAUDE.md", "../../docs/standards/api-style.md"), ("docs/one.md", "two.md"), ("CLAUDE.md", "~/.claude/notes.md")]:
        print(f"  {importer} + @{ref} -> {resolve(importer, ref)}")
    print(f"== expansion, at most {MAX_HOPS} hops (external import not approved)")
    lab = Memory(dict(IMPORT_LAB))
    for item in lab.loaded:
        print(f"  hop {item.hop}  {item.path}")
    for label, why in lab.skipped:
        print(f"  skipped {label}: {why}")
    print("== the same lab after the user approves the external import")
    approved = Memory(dict(IMPORT_LAB), approved_external=frozenset({"../shared/notes.md"}))
    print(f"  loaded: {approved.order()}")
    print("== a cycle is cut where it closes")
    loop = Memory(dict(IMPORT_LAB_LOOP))
    print(f"  loaded: {loop.order()}  skipped: {loop.skipped}")
    print("== selective imports: each package pulls in only its own standards")
    for launch in ("packages/api", "packages/web"):
        mem = person_view(TRACKED, launch=launch)
        print(f"  launched in {launch}: {[p for p in mem.order() if p.startswith('docs/')]}")


if __name__ == "__main__":
    main(sys.argv[1:])
