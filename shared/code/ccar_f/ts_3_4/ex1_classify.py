"""Example 1 — a task classifier: guide-backed signals, a score and a recommendation with reasons.

Run: python3 -m ccar_f.ts_3_4.ex1_classify
"""
from __future__ import annotations

import sys

from .classify import PLAN_THRESHOLD, classify
from .fixtures import REQUESTS


def main(argv: list[str]) -> None:
    print(f"== score at or above {PLAN_THRESHOLD} recommends plan mode (a teaching threshold, not a documented one)")
    for r in REQUESTS:
        v = classify(r)
        print(f"-- {r['id']}: {r['text']}")
        print(f"  score {v.score:+d} -> {v.recommendation}")
        for why in v.reasons:
            print(f"      {why}")


if __name__ == "__main__":
    main(sys.argv[1:])
