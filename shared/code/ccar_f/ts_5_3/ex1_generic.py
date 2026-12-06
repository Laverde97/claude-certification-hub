"""Example 1: the same week, reported with a generic status and with structured context."""
from __future__ import annotations

import sys

from .coordinator import coverage_summary, render, run_degrading
from .report import final_message, investigate, tool_result_block
from .world import TOPICS, make_world


def main(argv: list[str] | None = None) -> None:
    for style in ("generic", "structured"):
        feeds = make_world()
        lines, actions = run_degrading(feeds, TOPICS, "this week", style)
        print(f"== style: {style}")
        for topic, action in actions:
            print(f"  coordinator on {topic:<16}-> {action.kind:<12} {action.why}")
        print(render(lines))
        repeats = sum(f.calls - 1 for f in feeds.values() if f.script[0][0] in ("denied", "cutoff"))
        print(f"  {coverage_summary(lines)}; repeat calls to feeds that cannot recover: {repeats}\n")
    print("What crosses the boundary for the refused tariff feed:")
    report = investigate(make_world()["tariffs"], "this week")
    print("  final message of the subagent:", final_message(report))
    block = tool_result_block(report)
    print(f"  as a tool_result: is_error={block['is_error']} (one boolean); the kind of failure travels inside content")


if __name__ == "__main__":
    main(sys.argv[1:])
