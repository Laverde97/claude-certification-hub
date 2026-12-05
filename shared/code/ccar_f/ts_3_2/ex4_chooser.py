"""Example 4 — skill or CLAUDE.md, and the personal variant that needs a different name.

Run: python3 -m ccar_f.ts_3_2.ex4_chooser
"""
from __future__ import annotations

import sys

from .chooser import check_personal_variant, choose, suggest_name
from .fixtures import INSTRUCTIONS, WORLD
from .registry import load


def main(argv: list[str]) -> None:
    print("== where does each instruction belong")
    total_always = 0
    for inst in INSTRUCTIONS:
        c = choose(inst)
        total_always += c.always_words
        print(f"  {inst['id']:11} -> {c.where}")
        print(f"      {c.reason}; always in context: {c.always_words} words, on use: {c.on_use_words} words")
    print(f"  total always in context with this placement: {total_always} words")
    naive = sum(i["words"] for i in INSTRUCTIONS)
    print(f"  if everything went into CLAUDE.md: {naive} words in every session")
    print("== personal variants")
    entries = load(WORLD)
    for name in ("review", "security-baseline", "standup", "release-checklist"):
        r = check_personal_variant(name, [e for e in entries if not (e.scope == "personal" and e.name == name)])
        print(f"  ~/.claude/skills/{name}/: {r['verdict']}")
    print(f"  suggested name for a personal variant of review: {suggest_name('review', entries)}")


if __name__ == "__main__":
    main(sys.argv[1:])
