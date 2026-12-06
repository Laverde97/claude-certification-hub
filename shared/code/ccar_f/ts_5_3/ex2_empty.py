"""Example 2: a valid empty result, a hidden failure, and the opposite mistake of retrying emptiness."""
from __future__ import annotations

import sys

from .coordinator import decide
from .report import STYLES, investigate
from .world import make_world


def main(argv: list[str] | None = None) -> None:
    print("A. Customs holds, two different weeks, one suppressing subagent")
    for label, denied in (("query worked, no holds", False), ("feed refused the credential", True)):
        feeds = make_world(customs_denied=denied)
        msg = STYLES["suppressed"](investigate(feeds["customs"], "this week"))
        print(f"   {label:<30} -> message {msg} -> coordinator: {decide(msg).kind}")
    print("   identical messages, so the briefing will say 'none found' in both weeks\n")

    print("B. The same two weeks with structured reports")
    for label, denied in (("query worked, no holds", False), ("feed refused the credential", True)):
        feeds = make_world(customs_denied=denied)
        msg = STYLES["structured"](investigate(feeds["customs"], "this week"))
        act = decide(msg)
        print(f"   {label:<30} -> status {msg['status']:<5} failure_type {str(msg.get('failure_type')):<7} -> {act.kind}")

    print("\nC. The opposite mistake: treating an empty result as a failure")
    feed = make_world()["customs"]
    for attempt in range(1, 4):
        found = feed.query("this week")
        print(f"   retry {attempt}: {len(found)} records")
    print(f"   {feed.calls} calls, no new information; an empty result is an answer")


if __name__ == "__main__":
    main(sys.argv[1:])
