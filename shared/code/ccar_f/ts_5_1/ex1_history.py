"""Example 1: the request is the memory, and a vague summary quietly drops the figures."""
from __future__ import annotations

import sys

from .history import CASE, TURNS, compact, render, reply, survives, vague_summary


def main(argv: list[str] | None = None) -> None:
    print("A. Same question, with and without the earlier turns in the request")
    print("  without history:", reply([{"role": "user", "text": "What is my claim number?"}], "claim number"))
    print("  with history   :", reply(TURNS, "claim number"))

    print("\nB. After compacting the first five turns into a vague summary (last 2 turns kept)")
    compacted = compact(TURNS, 2, vague_summary(TURNS))
    print(render(compacted))
    print("\nfact            in full history  after compaction")
    full, after = survives(render(TURNS)), survives(render(compacted))
    for key in CASE:
        print(f"{key:<15} {str(full[key]):<16} {after[key]}")
    print("\nAsked afterwards:", reply(compacted, "claim number"), "|", reply(compacted, "deposit"))


if __name__ == "__main__":
    main(sys.argv[1:])
