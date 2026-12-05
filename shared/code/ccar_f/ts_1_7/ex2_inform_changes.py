"""Example 2 — resuming after a small code change: inform the session, re-read only that file.

Run: python3 -m ccar_f.ts_1_7.ex2_inform_changes

Overnight, a teammate changed auth/session.py (TTL 3600 -> 900, refresh rotates tokens).
Resumed as is, the session still "knows" TTL = 3600 from yesterday's tool result, and its
answer is wrong. Resumed with a change notice, it re-reads exactly the one changed file
(targeted re-analysis) instead of re-exploring all five files.
"""
from __future__ import annotations

import sys

from .ex1_named_resume import NAME, day1
from .sessions import WORKSPACES, NamedSessionStore, change_notice, stale_files


def answer_from_history(store: NamedSessionStore, sid: str) -> str:
    """The TTL the session would cite: from the latest read of auth/session.py in its history."""
    import json
    for m in reversed(store.sessions[sid]):
        if m["role"] == "tool_result" and json.loads(m["content"])["read"] == "auth/session.py":
            return json.loads(m["content"])["content"].split("\n")[0]
    return "unknown"


def main(argv: list[str]) -> None:
    today = WORKSPACES["day2_small_change"]
    store = NamedSessionStore()
    day1(store)
    sid = store.resume_named(NAME)
    stale = stale_files(store, sid, today)
    print(f"[resume as is      ] stale results: {stale}; session would cite: {answer_from_history(store, sid)}")
    notice = change_notice(stale, [])
    print("[notice] " + notice.replace("\n", "\n[notice] "))
    store.append(sid, "user", notice)
    rereads = [store.read_file(sid, today, p) for p in stale]           # targeted: only what changed
    print(f"[resume and inform ] re-read {len(rereads)} file(s) instead of {len(today)}; session now cites: {answer_from_history(store, sid)}")
    print(f"[resume and inform ] stale after re-read: {stale_files(store, sid, today) or 'none'}")


if __name__ == "__main__":
    main(sys.argv[1:])
