"""Example 2 — how often to submit when results are due 40 hours after arrival.

Run: python3 -m ccar_f.ts_4_5.ex2_cadence
"""
from __future__ import annotations

import sys

from .schedule import longest_window, worst_case

DEADLINE, AFTER, RECOVERY = 40, 2, 6  # hours; assumptions of this scenario


def main(argv: list[str]) -> None:
    print(f"deadline {DEADLINE} h, own processing {AFTER} h")
    for recovery in (0, RECOVERY):
        print(f"== {recovery} h reserved for requests that do not succeed")
        print(f"   longest window: {longest_window(DEADLINE, AFTER, recovery)} h")
        for window in (6, 8, 12, 24):
            total = worst_case(window, AFTER, recovery)
            print(f"   every {window:2} h -> worst case {total} h  {'fits' if total <= DEADLINE else 'MISSES'}")
    print(f"deadline 26 h, same work: longest window {longest_window(26, AFTER)}")


if __name__ == "__main__":
    main(sys.argv[1:])
