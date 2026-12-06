"""Example 5: a briefing without and with coverage annotations."""
from __future__ import annotations

import sys

from .coordinator import caveat_missing, render, run_degrading
from .world import TOPICS, make_world


def main(argv: list[str] | None = None) -> None:
    lines, _ = run_degrading(make_world(), TOPICS, "this week")
    for annotated in (False, True):
        print(f"== annotated: {annotated}")
        print(render(lines, annotated))
        missing = caveat_missing(lines, annotated)
        print(f"   topics that need a caveat and show none: {len(missing)}" + (f" ({', '.join(missing)})" if missing else ""))
        print()
    gaps = [ln["topic"] for ln in lines if ln["status"] == "gap"]
    print(f"A reader of the plain version cannot see that {', '.join(gaps) or 'nothing'} is missing: the topic is simply absent.")


if __name__ == "__main__":
    main(sys.argv[1:])
