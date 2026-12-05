"""Example 1 — hub-and-spoke: a coordinator delegates in parallel, subagents run in isolation.

Run: python3 -m ccar_f.ts_1_2.ex1_hub_and_spoke

What to observe:
  * the coordinator emits four delegate_* calls in ONE response: they are independent, so a
    production coordinator runs them concurrently (here they run in order, for a
    deterministic trace);
  * each search subagent's first request contains ONE message, its task: it never sees the
    coordinator's history (its whole context ends at 4 messages: task, tool call, result, answer);
  * the synthesis task is built from the tool_results the coordinator RECEIVED (aggregation
    through the hub) and carries them explicitly, as structured data with source ids;
  * every hop goes through the coordinator, so the trace shows the whole flow.
"""
from __future__ import annotations

import json
import sys

from ..ts_1_1.mock_client import TextBlock, Turn
from .orchestration import TOPICS, Coordinator, Decide, delegate, findings_task, hub_findings, research_team

QUESTION = "What is the impact of AI on agriculture?"


def coordinator_script() -> list:
    return [
        # Decomposition: one distinct subtopic per search subagent (no overlap, full coverage).
        Turn([delegate(f"toolu_c{i}", f"search_{t.replace('-', '_')}", f"Find evidence on AI in {t}.")
              for i, t in enumerate(TOPICS, 1)], "tool_use"),
        # Aggregation: findings that came back through the hub are written into the synthesis task.
        Decide(lambda history: Turn([delegate("toolu_c5", "synthesis", findings_task(
            "Write a synthesis across areas. Keep source ids. Report gaps.", hub_findings(history)))], "tool_use")),
        Turn([TextBlock("AI adoption appears in crops, livestock, supply chain and farm labour (sources S1–S5); "
                        "no coverage gaps reported.")], "end_turn"),
    ]


def main(argv: list[str]) -> None:
    coord = Coordinator(research_team())
    result = coord.run(QUESTION, coordinator_script())
    for event in result["trace"]:
        print(f"[trace] {json.dumps(event)}")
    print(f"[result] status={result['status']} coordinator_context_messages={result['coordinator_context_messages']}")
    print(f"[answer] {result['answer']}")


if __name__ == "__main__":
    main(sys.argv[1:])
