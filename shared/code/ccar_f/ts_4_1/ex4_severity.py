"""Example 4 — severity levels with one concrete code example each, against an adjective only.

Run: python3 -m ccar_f.ts_4_1.ex4_severity
"""
from __future__ import annotations

import sys

from .severity import EXAMPLES, FINDINGS, LEVELS, across_runs, anchor_lines, between_classifiers, labels, with_rubric


def main(argv: list[str]) -> None:
    print("== the example anchoring each level")
    for lv in reversed(LEVELS):
        print(f"  {lv:8} impact {EXAMPLES[lv].impact:.1f}: {EXAMPLES[lv].code.splitlines()[0]}")
    print("  lines shared by both classifiers when examples are given: " + ", ".join(f"{x:.1f}" for x in anchor_lines()))
    for flag, title in ((False, "adjectives only ('critical = very serious')"), (True, "one concrete code example per level")):
        print(f"== {title}")
        a, b = labels("A", 0, flag), labels("B", 0, flag)
        for f, la, lb in zip(FINDINGS, a, b):
            print(f"  {f.fid} team={f.team_level:8} A={la:8} B={lb:8}{'  <-- disagree' if la != lb else ''}")
        print(f"  agreement between A and B: {between_classifiers(flag):.0%}")
        print(f"  agreement of A across three runs: {across_runs(flag):.0%}")
        print(f"  agreement of A with the team's rubric: {with_rubric(flag):.0%}")


if __name__ == "__main__":
    main(sys.argv[1:])
