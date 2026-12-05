"""Example 2 — dynamic delegation: invoke only the subagents a question needs.

Run: python3 -m ccar_f.ts_1_2.ex2_dynamic_selection

A coordinator that always runs the full pipeline (every search subagent, then synthesis)
pays the same cost for a one-fact question as for a broad survey. A coordinator that
analyses the question first selects the subagents dynamically.
"""
from __future__ import annotations

import sys

from ..ts_1_1.mock_client import TextBlock, Turn
from .orchestration import TOPICS, Coordinator, Decide, delegate, findings_task, hub_findings, research_team

NARROW = "Which source discusses AI for scheduling harvest crews?"
BROAD = "How is AI changing agriculture?"


def dynamic_narrow() -> list[Turn]:
    return [Turn([delegate("toolu_n1", "search_farm_labour", "Find the source on AI for harvest crew scheduling.")], "tool_use"),
            Turn([TextBlock("Source S4 (2026-01) covers harvest crew scheduling in orchards.")], "end_turn")]


def full_pipeline(question_id: str) -> list:
    return [Turn([delegate(f"toolu_{question_id}{i}", f"search_{t.replace('-', '_')}", f"Find evidence on AI in {t}.")
                  for i, t in enumerate(TOPICS, 1)], "tool_use"),
            Decide(lambda h: Turn([delegate(f"toolu_{question_id}9", "synthesis",
                                            findings_task("Synthesise.", hub_findings(h)))], "tool_use")),
            Turn([TextBlock("Synthesis across four areas (S1–S5).")], "end_turn")]


def run(script: list) -> tuple[int, int]:
    coord = Coordinator(research_team())
    result = coord.run("q", script)
    delegations = sum(1 for e in result["trace"] if e["event"] == "delegate")
    model_calls = sum(1 for e in result["trace"] if e["event"] == "plan") + 1
    return delegations, model_calls


def main(argv: list[str]) -> None:
    rows = [("narrow question", "dynamic", run(dynamic_narrow())),
            ("narrow question", "always full pipeline", run(full_pipeline("a"))),
            ("broad question", "dynamic", run(full_pipeline("b")))]  # a broad question genuinely needs everyone
    for question, strategy, (delegations, calls) in rows:
        print(f"[{question:<15}] {strategy:<21} subagent runs={delegations} coordinator calls={calls}")


if __name__ == "__main__":
    main(sys.argv[1:])
