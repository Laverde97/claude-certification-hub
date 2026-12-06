"""Example 1: one window, eight questions. Early findings stop being citable, and answers turn generic."""
from __future__ import annotations

import sys

from .engine import explore
from .world import ferry_world


def main(argv: list[str] | None = None) -> None:
    world = ferry_world()
    run = explore(world, limit=700, label="direct")
    print(f"== {world.name}: the main agent reads everything itself, window of 700 words")
    for qid, kind, text in run.answers:
        print(f"  {qid} {kind:<8} {text}")
    print(f"  specific answers: {run.specific} of {len(run.answers)}; words read: {run.read_words}; items dropped from the window: {run.dropped}")

    print("\n== the same run with larger windows")
    for limit in (700, 1500, 2500, 3000):
        r = explore(world, limit=limit)
        print(f"  window {limit:>4}: {r.specific} of {len(r.answers)} specific, {r.dropped} items dropped")
    smallest = next(n for n in range(300, 5001, 50) if explore(world, limit=n).specific == len(world.questions))
    print(f"  smallest window (in steps of 50) that keeps all eight findings: {smallest}")
    print("  the window that is enough grows with the amount read, so a bigger window only moves the failure later")


if __name__ == "__main__":
    main(sys.argv[1:])
