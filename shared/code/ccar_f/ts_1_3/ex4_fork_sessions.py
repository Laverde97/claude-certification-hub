"""Example 4 — forking a session: one analysis done once, then two refactoring ideas tried on separate copies.

Run: python3 -m ccar_f.ts_1_3.ex4_fork_sessions

An agent analyses a legacy module once (the baseline). Two refactoring approaches are then
explored. Forking (like the SDK's `resume` + `fork_session=True`) gives each approach a copy
of the baseline under a new session id instead of continuing the baseline (in this model the
baseline stays unchanged; X-12). Continuing the same session for both makes approach B see
approach A's exploration.
"""
from __future__ import annotations

import sys

from .subagents import SessionStore

BASELINE = ["Read billing/legacy.py (1,900 lines).", "Mapped 14 pricing rules and 3 duplicated tax paths."]


def baseline(store: SessionStore) -> str:
    sid = store.create("Analyse billing/legacy.py before refactoring.")
    for note in BASELINE:
        store.append(sid, "assistant", note)
    return sid


def explore(store: SessionStore, sid: str, approach: str) -> None:
    store.append(sid, "user", f"Explore approach: {approach}.")
    store.append(sid, "assistant", f"[{approach}] prototype and risks noted.")


def leaked(history: list[dict], other: str) -> bool:
    return any(other in m["content"] for m in history)


def main(argv: list[str]) -> None:
    store = SessionStore()
    base = baseline(store)
    a = store.resume(base, fork_session=True)
    b = store.resume(base, fork_session=True)
    explore(store, a, "strategy pattern")
    explore(store, b, "rules table")
    print(f"[fork] baseline={base} ({len(store.sessions[base])} msgs, unchanged) "
          f"A={a} B={b} B sees A: {leaked(store.sessions[b], 'strategy pattern')}")

    store2 = SessionStore()
    same = baseline(store2)
    explore(store2, store2.resume(same), "strategy pattern")
    explore(store2, store2.resume(same), "rules table")
    print(f"[same session] one session ({len(store2.sessions[same])} msgs) "
          f"B sees A: {leaked(store2.sessions[same], 'strategy pattern')}; baseline no longer available")


if __name__ == "__main__":
    main(sys.argv[1:])
