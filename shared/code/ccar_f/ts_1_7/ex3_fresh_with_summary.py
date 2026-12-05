"""Example 3 — after a large refactor: start fresh with a structured summary.

Run: python3 -m ccar_f.ts_1_7.ex3_fresh_with_summary

Overnight, auth/ was moved to identity/ and signatures changed. Every file the session read
is now changed or deleted, so resuming would carry stale tool results into every answer.
A new session seeded with a structured summary keeps the conclusions (as hypotheses to
verify) and the list of changed files, and none of the stale file contents.
"""
from __future__ import annotations

import json
import sys

from .ex1_named_resume import NAME, day1
from .sessions import WORKSPACES, NamedSessionStore, choose_strategy, stale_files, structured_summary


def main(argv: list[str]) -> None:
    today = WORKSPACES["day2_refactor"]
    store = NamedSessionStore()
    old = day1(store)
    stale = stale_files(store, old, today)
    print(f"[check   ] stale: {len(stale)}/{len(store.reads(old))} files -> {choose_strategy(stale, len(store.reads(old)))}")
    summary = structured_summary(store, old, stale)
    fresh = store.create_named("auth-ttl-investigation-v2", summary)
    carried = sum(1 for m in store.sessions[fresh] if m["role"] == "tool_result")
    print(f"[fresh   ] {fresh} starts with {len(store.sessions[fresh])} message(s); stale tool results carried: {carried}")
    print(f"[summary ] {json.dumps(json.loads(summary)['findings_from_previous_session'])}")
    print(f"[resume  ] the old session would carry {sum(1 for m in store.sessions[old] if m['role'] == 'tool_result')} stale tool results")


if __name__ == "__main__":
    main(sys.argv[1:])
