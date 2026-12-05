"""Example 1 — which memory files load at launch, in what order, and which wait until Claude touches a directory.

Run: python3 -m ccar_f.ts_3_1.ex1_hierarchy_loading
"""
from __future__ import annotations

import sys

from .fixtures import ALICE_LOCAL, ALICE_USER, MANAGED, TRACKED
from .memory import SHARING
from .report import person_view


def main(argv: list[str]) -> None:
    print("== launched at the project root (Alice has a user file, a local file and a managed policy applies)")
    root = person_view(TRACKED, user=ALICE_USER, local=ALICE_LOCAL, managed=MANAGED)
    for item in root.loaded:
        print(f"  {item.scope:8} {item.path:34} <- {item.why}")
    print("  waiting:")
    for path, why in root.not_loaded():
        print(f"    {path}: {why}")
    print("== Claude edits packages/api/src/orders.py: its directory files load, the root files stay")
    print(f"  newly loaded: {root.touch('packages/api/src/orders.py')}")
    print(f"  still waiting for a touch: {[p for p, _ in root.not_loaded() if p.endswith('CLAUDE.md')]}")
    print("== concatenated, not overriding: the order is the whole story")
    for i, path in enumerate(root.order(), 1):
        print(f"  {i:2}. {path}")
    print("== the same project, launched inside packages/api")
    inner = person_view(TRACKED, user=ALICE_USER, launch="packages/api")
    print(f"  at launch: {inner.order()}")
    print(f"  packages/web/CLAUDE.md loaded: {'packages/web/CLAUDE.md' in inner.order()}; touching packages/web/src/App.tsx adds {inner.touch('packages/web/src/App.tsx')}")
    print("== who gets each level")
    for scope in ("managed", "user", "project", "local"):
        print(f"  {scope:8} -> {SHARING[scope]}")


if __name__ == "__main__":
    main(sys.argv[1:])
