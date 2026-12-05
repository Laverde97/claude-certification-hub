"""Example 4 — error handling and observability through the hub.

Run: python3 -m ccar_f.ts_1_2.ex4_errors_observability

The farm-labour search subagent times out. Because every subagent result flows through the
coordinator, the failure arrives as a structured error (failure type, attempted task,
partial results: empty here, because the timeout happens before any result) instead of
crashing the run or disappearing as an empty success. The coordinator proceeds with the
results it did receive, and the final answer states the gap.
The trace records each plan and each delegation with its status.
"""
from __future__ import annotations

import json
import sys

from ..ts_1_1.mock_client import TextBlock, Turn
from .orchestration import Coordinator, Decide, delegate, findings_task, hub_findings, research_team


def coordinator_script() -> list:
    return [
        Turn([delegate("toolu_e1", "search_crops", "Find evidence on AI in crops."),
              delegate("toolu_e2", "search_livestock", "Find evidence on AI in livestock."),
              delegate("toolu_e3", "search_supply_chain", "Find evidence on AI in supply-chain."),
              delegate("toolu_e4", "search_farm_labour", "Find evidence on AI in farm labour.")], "tool_use"),
        # The coordinator saw toolu_e4 come back with is_error: it proceeds with what it has.
        Decide(lambda h: Turn([delegate("toolu_e5", "synthesis", findings_task(
            "Synthesise; the farm-labour search failed (timeout), so report farm labour as a coverage gap.",
            hub_findings(h)))], "tool_use")),   # only the successful results are aggregated
        Turn([TextBlock("AI adoption is documented in crops, livestock and supply chain (S1, S2, S3, S5). "
                        "Coverage gap: farm labour could not be searched (timeout); results for farm labour are pending.")], "end_turn"),
    ]


def main(argv: list[str]) -> None:
    coord = Coordinator(research_team(failing={"farm-labour": "timeout after 30 s"}))
    result = coord.run("How is AI changing agriculture?", coordinator_script())
    for e in result["trace"]:
        print(f"[trace] {json.dumps(e)}")
    print(f"[result] status={result['status']}")
    print(f"[answer] {result['answer']}")


if __name__ == "__main__":
    main(sys.argv[1:])
