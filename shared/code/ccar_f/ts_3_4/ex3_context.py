"""Example 3 — a context budget: verbose discovery inline against discovery delegated to an Explore-style subagent.

Run: python3 -m ccar_f.ts_3_4.ex3_context
"""
from __future__ import annotations

import sys

from .context import run, subagent_own_context
from .fixtures import WINDOW_TOKENS


def show(title: str, steps) -> None:
    print(f"== {title}")
    for s in steps:
        print(f"  {s.phase:55} +{s.added:6,}  total {s.total:7,} of {WINDOW_TOKENS:,}  {s.status}")
    if steps[-1].status == "exhausted":
        print("  the main context ran out before the task finished")
    else:
        print(f"  finished with {WINDOW_TOKENS - steps[-1].total:,} tokens to spare")


def main(argv: list[str]) -> None:
    show("everything in the main conversation", run(False))
    show("discovery delegated to an Explore-style subagent", run(True))
    used, status = subagent_own_context()
    print(f"== the subagent's own context for the same reading: {used:,} of {WINDOW_TOKENS:,} ({status}); none of it reaches the main context")
    show("a subagent that returns far too much (60,000 tokens of raw dump instead of a summary)", run(True, summary_tokens=60_000))


if __name__ == "__main__":
    main(sys.argv[1:])
