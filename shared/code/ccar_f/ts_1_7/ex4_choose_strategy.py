"""Example 4 — choosing how to continue: resume, resume and inform, or start fresh.

Run: python3 -m ccar_f.ts_1_7.ex4_choose_strategy

The rule is driven by how much of the prior context is still valid: nothing changed ->
resume; a few files changed -> resume and name the changed files; most results stale (or
the prior context is irrelevant) -> start fresh, with a structured summary when the earlier
conclusions are still useful. The 50 % threshold is a teaching assumption, not a rule from
the guide.
"""
from __future__ import annotations

import sys

from .ex1_named_resume import day1
from .sessions import STALE_THRESHOLD, WORKSPACES, NamedSessionStore, choose_strategy, stale_files


def main(argv: list[str]) -> None:
    print(f"[rule] threshold for a fresh start: more than {STALE_THRESHOLD:.0%} of the files read are stale (assumption)")
    for label, ws in (("nothing changed", WORKSPACES["day1"]), ("one file changed", WORKSPACES["day2_small_change"]),
                      ("large refactor", WORKSPACES["day2_refactor"])):
        store = NamedSessionStore()
        sid = day1(store)
        stale = stale_files(store, sid, ws)
        print(f"[{label:<16}] stale {len(stale)}/{len(store.reads(sid))} -> {choose_strategy(stale, len(store.reads(sid)))}")
    print(f"[new unrelated task] -> {choose_strategy({}, 3, prior_context_relevant=False)}")


if __name__ == "__main__":
    main(sys.argv[1:])
