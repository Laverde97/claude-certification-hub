"""Example 2 — a noisy category lowers what developers act on in an accurate one.

Run: python3 -m ccar_f.ts_4_1.ex2_trust
"""
from __future__ import annotations

import sys

from .fixtures import CASES
from .trust import config, posted, simulate

WEEKS = 6
SCENARIOS = (
    ("A. bugs and security only (explicit prompt)", config(bug="explicit", security="explicit")),
    ("B. the same, plus comments with the vague prompt", config(comments="vague", bug="explicit", security="explicit")),
    ("C. the same as B with the comment category disabled", config(bug="explicit", security="explicit")),
)


def main(argv: list[str]) -> None:
    for title, cfg in SCENARIOS:
        out = posted(cfg)
        good = [c for c in out if c.category in ("bug", "security")]
        print(f"== {title}")
        print(f"  posted per week: {len(out)}; bug and security findings: {len(good)}, all correct (precision {sum(c.real for c in good) / len(good):.2f})")
        print("  week  trust  bug/security findings acted on")
        for w in simulate([cfg] * WEEKS):
            print(f"  {w.number:4}  {w.trust:5.2f}  {w.acted_on_bug_security:5.1f}")
    print("== the accurate category is identical in A, B and C; what changes is how much of it gets acted on")
    print(f"  cases per week: {len(CASES)}")


if __name__ == "__main__":
    main(sys.argv[1:])
