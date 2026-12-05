"""Example 4 — choosing the decomposition pattern, and what goes wrong with the other one.

Run: python3 -m ccar_f.ts_1_6.ex4_choose_pattern

  A. fixed chain on an open-ended task: the pre-written plan never includes `clock`, which is
     only discovered while testing `payments`;
  B. adaptive decomposition on a predictable review: it generates the same steps the fixed
     chain already has, plus a planning step on every run (and, with a real model, a plan
     that can vary between runs);
  C. the selection rule: chain when the aspects are known up front, adaptive when what to do
     next depends on what is found.
"""
from __future__ import annotations

import sys

from .decomposition import DATA, FILES, adaptive_plan, adaptive_review, ordered_plan

LEGACY = DATA["legacy"]

TASKS = {
    "security + style + tests review of a PR": {"aspects_known_up_front": True, "next_step_depends_on_findings": False},
    "add comprehensive tests to a legacy codebase": {"aspects_known_up_front": False, "next_step_depends_on_findings": True},
    "nightly migration report with fixed sections": {"aspects_known_up_front": True, "next_step_depends_on_findings": False},
    "investigate intermittent checkout failures": {"aspects_known_up_front": False, "next_step_depends_on_findings": True},
}


def choose(task: dict) -> str:
    if task["next_step_depends_on_findings"]:
        return "dynamic adaptive decomposition"
    if task["aspects_known_up_front"]:
        return "prompt chaining (fixed sequential pipeline)"
    return "map the task first, then decide"


def main(argv: list[str]) -> None:
    fixed = ordered_plan(LEGACY["modules"])[:4]
    adaptive_tested = [e["module"] for e in adaptive_plan(LEGACY) if e["step"] == "test"]
    print(f"[A fixed plan, open-ended task] tested={fixed}; 'clock' covered: {'clock' in fixed}")
    print(f"[  adaptive plan, same task   ] tested={adaptive_tested}; 'clock' covered: {'clock' in adaptive_tested}")
    review = adaptive_review(list(FILES))
    runs = [e["task"] for e in review if e["step"] == "run"]
    chain_steps = [f"analyse {p}" for p in FILES] + ["integration pass"]
    print(f"[B adaptive on a predictable review] steps identical to the chain: {runs == chain_steps}; "
          f"extra planning events: {sum(e['step'] == 'plan' for e in review)}")
    for name, task in TASKS.items():
        print(f"[C choose] {name:<46} -> {choose(task)}")


if __name__ == "__main__":
    main(sys.argv[1:])
