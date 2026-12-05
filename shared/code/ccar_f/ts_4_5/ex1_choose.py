"""Example 1 — choosing a route for six workloads (the rule is a teaching choice).

Run: python3 -m ccar_f.ts_4_5.ex1_choose
"""
from __future__ import annotations

import sys

from .schedule import choose

# name, someone waiting, needs tool results mid-task, deadline (h), own work after results (h), recovery (h)
WORKLOADS = (
    ("fraud screen at checkout", True, False, 0.01, 0, 0),
    ("monthly letter archive tagging", False, False, 240, 4, 30),
    ("ticket backlog needing CRM lookups", False, True, 72, 1, 30),
    ("field reports for a 12 h summary", False, False, 12, 1, 2),
    ("quarterly licence inventory", False, False, 120, 2, 30),
    ("check that blocks a hotfix release", True, False, 0.5, 0, 0),
)


def main(argv: list[str]) -> None:
    for name, waiting, tools, deadline, after, recovery in WORKLOADS:
        route, why = choose(waiting, tools, deadline, after, recovery)
        print(f"{name:36} {route:12} {why}")


if __name__ == "__main__":
    main(sys.argv[1:])
