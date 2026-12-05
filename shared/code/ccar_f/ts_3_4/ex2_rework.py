"""Example 2 — the cost of rework: direct execution against plan-then-execute, with the break-even probability.

Run: python3 -m ccar_f.ts_3_4.ex2_rework
"""
from __future__ import annotations

import sys

from .cost import compare, direct_cost, plan_cost, wasted_files
from .fixtures import TASKS


def main(argv: list[str]) -> None:
    print("== expected cost in edit units (one unit = one file changed); a teaching model")
    for tid, text, files, p in TASKS:
        c = compare(tid, files, p)
        shown = "planning never pays here" if c.break_even > 1 else f"planning pays above a chance of {c.break_even:.2f}"
        print(f"-- {tid}: {text}")
        print(f"  files {files}, chance the first approach is wrong {p:.2f}")
        print(f"  direct {c.direct:7.2f}   plan then execute {c.plan:7.2f}   -> {c.cheaper}; {shown}")
    print("== the migration t4, as the chance of a wrong first approach grows")
    files = 45
    print(f"  a wrong approach is noticed after {wasted_files(files)} files; planning costs {plan_cost(files)}")
    for p in (0.1, 0.3, 0.4, 0.5, 0.7):
        d = direct_cost(files, p)
        print(f"  chance {p:.1f}: direct {d:6.2f}  {'plan is cheaper' if plan_cost(files) < d else 'direct is cheaper'}")


if __name__ == "__main__":
    main(sys.argv[1:])
