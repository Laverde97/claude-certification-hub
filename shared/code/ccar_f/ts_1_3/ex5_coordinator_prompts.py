"""Example 5 — coordinator prompts: say what good looks like and leave the route to the subagent.

Run: python3 -m ccar_f.ts_1_3.ex5_coordinator_prompts

A deterministic review of two delegations for the same research task. The procedural one
fixes the steps ("search X, then open the first 3 results, then summarise") and leaves the
subagent nothing to adapt with when the steps do not fit what it finds. The goal-based one
states the goal, the quality bar, the scope and the output contract, and passes the
findings. This is a structural check of the prompt text (the checks match the section
labels that build_task writes), not a measurement of model quality.
"""
from __future__ import annotations

import sys

from .subagents import build_task, load_findings

PROCEDURAL = ("Step 1: search 'heat resilience city'. Step 2: open the first 3 results. "
              "Step 3: summarise each in 2 sentences. Step 4: stop.")
GOAL_BASED = build_task(
    goal="Find what the city does to protect vulnerable residents during heatwaves.",
    quality_criteria=["at least two independent sources per major measure", "prefer 2025–2026 documents",
                      "cite doc_id/url and page for every claim"],
    scope="heat resilience; exclude flooding and energy prices",
    findings=load_findings()[:2],
    output="JSON findings {claim, doc_id, url, page} plus gaps")

CHECKS = {
    "states the goal": lambda t: "Goal:" in t,
    "states quality criteria": lambda t: "Quality criteria:" in t,
    "bounds the scope": lambda t: "Scope:" in t,
    "passes prior findings": lambda t: "Findings from earlier agents" in t,
    "defines the output": lambda t: "Return:" in t,
    "free of rigid step lists": lambda t: "Step 1" not in t,
}


def review(text: str) -> dict[str, bool]:
    return {name: check(text) for name, check in CHECKS.items()}


def main(argv: list[str]) -> None:
    for label, text in (("procedural", PROCEDURAL), ("goal-based", GOAL_BASED)):
        r = review(text)
        missing = [k for k, ok in r.items() if not ok]
        print(f"[{label:<10}] {sum(r.values())}/{len(r)} checks; missing: {', '.join(missing) or 'none'}")


if __name__ == "__main__":
    main(sys.argv[1:])
