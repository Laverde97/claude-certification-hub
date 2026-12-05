"""Example 3 — adaptive decomposition of an open-ended task.

Run: python3 -m ccar_f.ts_1_6.ex3_adaptive_plan

Task: "add comprehensive tests to a legacy codebase". There is no fixed list of steps. The
agent first maps the structure, ranks high-impact areas (churn, incidents, low coverage),
orders the plan by dependencies, and re-plans when testing `payments` reveals an untested
`clock` dependency that was not in the initial map.
"""
from __future__ import annotations

import sys

from .decomposition import DATA, adaptive_plan, impact

LEGACY = DATA["legacy"]


def main(argv: list[str]) -> None:
    scores = {m: impact(v) for m, v in LEGACY["modules"].items()}
    print("[impact] " + ", ".join(f"{m}={s}" for m, s in sorted(scores.items(), key=lambda kv: -kv[1])))
    for event in adaptive_plan(LEGACY):
        print(f"[{event['step']}] " + ", ".join(f"{k}={v}" for k, v in event.items() if k != "step"))


if __name__ == "__main__":
    main(sys.argv[1:])
