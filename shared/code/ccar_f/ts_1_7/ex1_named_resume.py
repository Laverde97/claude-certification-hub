"""Example 1 — named sessions: resume a specific investigation by name the next day.

Run: python3 -m ccar_f.ts_1_7.ex1_named_resume

Day 1 opens a session named "auth-ttl-investigation" and reads three files. Day 2 resumes it
by name (the CLI equivalent is `claude --resume auth-ttl-investigation`): the whole history,
including the earlier tool results, is back. A typo in the name fails loudly instead of
silently starting an unrelated session. Forking the same session (TS 1.3) gives an
independent branch with the same history.
"""
from __future__ import annotations

import sys

from .sessions import WORKSPACES, NamedSessionStore

NAME = "auth-ttl-investigation"


def day1(store: NamedSessionStore) -> str:
    sid = store.create_named(NAME, "Why do users get logged out after an hour?")
    for path in ("auth/session.py", "auth/login.py", "api/middleware.py"):
        store.read_file(sid, WORKSPACES["day1"], path)
    store.note(sid, "TOKEN_TTL is 3600 s in auth/session.py; refresh() is never called by the middleware.")
    return sid


def main(argv: list[str]) -> None:
    store = NamedSessionStore()
    sid = day1(store)
    resumed = store.resume_named(NAME)
    print(f"[day 2] resume by name -> {resumed} (same session: {resumed == sid}); history={len(store.sessions[resumed])} messages")
    print(f"[day 2] files already read: {sorted(store.reads(resumed))}")
    try:
        store.resume_named("auth-tll-investigation")
    except KeyError as e:
        print(f"[typo ] {e.args[0]}")
    branch = store.resume_named(NAME, fork_session=True)
    print(f"[fork ] {branch}: independent copy with {len(store.sessions[branch])} messages (TS 1.3)")


if __name__ == "__main__":
    main(sys.argv[1:])
