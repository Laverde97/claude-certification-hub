"""Example 1 — where skills and commands live, and which one answers when two share a name.

Run: python3 -m ccar_f.ts_3_2.ex1_registry
"""
from __future__ import annotations

import sys

from .fixtures import WORLD
from .registry import context_words, load, resolve, shared_with_team


def main(argv: list[str]) -> None:
    entries = load(WORLD)
    resolved = resolve(entries)
    print(f"== {len(entries)} files found, {len(resolved)} distinct names")
    for e in entries:
        flag = "  (guide only: not in the fetched docs)" if e.guide_only else ""
        print(f"  {e.kind:7} {e.scope:10} {e.path}{flag}")
    print("== who answers to each name")
    for name, res in resolved.items():
        if res.winner:
            w = res.winner
            print(f"  /{name:24} -> {w.scope} {w.kind}, in the team repository: {shared_with_team(w)}")
            for entry, why in res.shadowed:
                print(f"      shadowed: {entry.path} ({why})")
        else:
            print(f"  /{name:24} -> AMBIGUOUS between {[e.path for e in res.ambiguous]}: no source says which wins; rename one")
    always, on_use = context_words(resolved)
    print("== what is in context")
    print(f"  descriptions always loaded: {always} words; bodies loaded only when used: {on_use} words")
    print("  CLAUDE.md for comparison: its whole text, in every session that includes it")


if __name__ == "__main__":
    main(sys.argv[1:])
