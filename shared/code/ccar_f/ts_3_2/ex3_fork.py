"""Example 3 — the main context with and without context: fork.

Run: python3 -m ccar_f.ts_3_2.ex3_fork
"""
from __future__ import annotations

import sys

from .fixtures import CONTEXT_LIMIT, HISTORY_WORDS
from .fork import SKILLS, run, turns_until_full


def main(argv: list[str]) -> None:
    print(f"== main conversation before: {HISTORY_WORDS} words; made-up budget {CONTEXT_LIMIT}")
    for name in ("audit-codebase", "brainstorm-alternatives"):
        print(f"-- {name}")
        for fork in (False, True):
            r = run(SKILLS[name], HISTORY_WORDS, fork)
            label = "with context: fork   " if fork else "without context: fork"
            print(f"  {label} main {r.main_after:5} (+{r.added_to_main:4})  subagent context {r.subagent_context:5}  "
                  f"turns left in main: {turns_until_full(r.main_after, CONTEXT_LIMIT)}")
    a, b = run(SKILLS["audit-codebase"], HISTORY_WORDS, False), run(SKILLS["audit-codebase"], HISTORY_WORDS, True)
    print(f"== the fork keeps {a.added_to_main - b.added_to_main} words out of the main context; "
          f"the work done is the same ({b.subagent_context} words read by the subagent)")
    print("== when fork hurts: the skill needs the conversation")
    for fork in (False, True):
        r = run(SKILLS["explain-last-failure"], HISTORY_WORDS, fork)
        where = "a forked subagent" if fork else "the main conversation"
        print(f"  fork={fork!s:5} the skill runs in {where}; it sees the history: {r.subagent_saw_history}  warnings: {r.warnings or 'none'}")
    print("== three audits in one session")
    for fork in (False, True):
        main_words = HISTORY_WORDS
        for _ in range(3):
            main_words = run(SKILLS["audit-codebase"], main_words, fork).main_after
        print(f"  fork={fork!s:5} main after three audits: {main_words:5}  turns left: {turns_until_full(main_words, CONTEXT_LIMIT)}")


if __name__ == "__main__":
    main(sys.argv[1:])
