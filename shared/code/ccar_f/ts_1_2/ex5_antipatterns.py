"""Example 5 — orchestration anti-patterns vs the correct design, on the same question.

Run: python3 -m ccar_f.ts_1_2.ex5_antipatterns

  A. narrow_decomposition  — the coordinator splits "AI in agriculture" into three crop-farming
                              subtopics; every subagent succeeds, yet coverage is 1 of 4 areas
  B. assumed_inheritance   — the synthesis task says "synthesise the findings above", assuming the
                              subagent can see the coordinator's history; it cannot
  C. correct               — distinct subtopics across areas, findings passed explicitly
"""
from __future__ import annotations

import json
import sys

from ..ts_1_1.mock_client import TextBlock, Turn
from .orchestration import TOPICS, Coordinator, Decide, delegate, findings_task, hub_findings, research_team

QUESTION = "What is the impact of AI on agriculture?"


def narrow_decomposition() -> list:
    subtopics = ["crop-yield prediction", "drone imaging", "soil sensors"]  # all inside crop farming
    # All three go to the crops searcher; its mock ignores the task text, which is enough
    # here: the point is that no other area was ever assigned.
    return [Turn([delegate(f"toolu_a{i}", "search_crops", f"Find evidence on AI in {s}.")
                  for i, s in enumerate(subtopics, 1)], "tool_use"),
            Decide(lambda h: Turn([delegate("toolu_a9", "synthesis", findings_task("Synthesise.", hub_findings(h)))], "tool_use")),
            Turn([TextBlock("AI is transforming crop-yield prediction, drone imaging and soil sensors.")], "end_turn")]


def assumed_inheritance() -> list:
    return [Turn([delegate(f"toolu_b{i}", f"search_{t.replace('-', '_')}", f"Find evidence on AI in {t}.")
                  for i, t in enumerate(TOPICS, 1)], "tool_use"),
            Turn([delegate("toolu_b9", "synthesis", "Synthesise the findings above into a report.")], "tool_use"),
            Turn([TextBlock("The synthesis could not be produced from the delegated context.")], "end_turn")]


def correct() -> list:
    return [Turn([delegate(f"toolu_c{i}", f"search_{t.replace('-', '_')}", f"Find evidence on AI in {t}.")
                  for i, t in enumerate(TOPICS, 1)], "tool_use"),
            Decide(lambda h: Turn([delegate("toolu_c9", "synthesis",
                                            findings_task("Synthesise. Keep source ids.", hub_findings(h)))], "tool_use")),
            Turn([TextBlock("AI adoption across crops, livestock, supply chain and farm labour (S1–S5).")], "end_turn")]


def evaluate(script: list) -> dict:
    coord = Coordinator(research_team())
    coord.run(QUESTION, script)
    synth = [e for e in coord.trace if e["event"] == "delegate" and e["agent"] == "synthesis"][-1]
    searched = {e["agent"] for e in coord.trace if e["event"] == "delegate" and e["agent"] != "synthesis"}
    failures = sum(1 for e in coord.trace if e["event"] == "delegate" and e["status"] != "ok")
    return {"areas_searched": len(searched), "subagent_failures": failures, "synthesis_gaps": synth["gaps"]}


def compare() -> dict:
    return {"A narrow_decomposition": evaluate(narrow_decomposition()),
            "B assumed_inheritance": evaluate(assumed_inheritance()),
            "C correct": evaluate(correct())}


def main(argv: list[str]) -> None:
    for name, r in compare().items():
        ok = r["areas_searched"] == 4 and r["synthesis_gaps"] == 0
        print(f"[{'OK ' if ok else 'BAD'}] {name:<22} areas searched={r['areas_searched']}/4 "
              f"subagent failures={r['subagent_failures']} synthesis gaps={r['synthesis_gaps']}")


if __name__ == "__main__":
    main(sys.argv[1:])
