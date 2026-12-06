"""Example 4: stopping the whole workflow at the first failure, against continuing with what is available."""
from __future__ import annotations

import sys

from .coordinator import coverage_summary, render, run_aborting, run_degrading
from .world import TOPICS, make_world


def main(argv: list[str] | None = None) -> None:
    aborted = run_aborting(make_world(), TOPICS, "this week")
    print("A. Abort at the first failure")
    print(render(aborted))
    print(f"   {coverage_summary(aborted)}\n")
    kept, _ = run_degrading(make_world(), TOPICS, "this week")
    print("B. Continue, and say what is missing")
    print(render(kept))
    print(f"   {coverage_summary(kept)}\n")
    print("C. When stopping is right: every topic is needed for the decision (not modelled here; see the page)")


if __name__ == "__main__":
    main(sys.argv[1:])
