"""Example 3 — iterative refinement: evaluate synthesis for gaps, re-delegate, re-synthesise.

Run: python3 -m ccar_f.ts_1_2.ex3_iterative_refinement

The first decomposition misses two areas. The synthesis subagent reports coverage
gaps. The (scripted) coordinator's next decisions are computed from what it received: it
re-delegates targeted searches for exactly the reported gaps, re-runs the synthesis, and
ends only when the latest synthesis reports no gaps. `max_rounds` and the coordinator's
`max_calls` are safeguards: if gaps remain at the limit, the answer states them.
"""
from __future__ import annotations

import json
import sys

from ..ts_1_1.mock_client import TextBlock, Turn
from .orchestration import Coordinator, Decide, delegate, findings_task, hub_findings, last_synthesis_gaps, research_team

MAX_ROUNDS = 3


def gap_topic(gap: str) -> str:
    return gap.removeprefix("no findings for ")      # synthesis gaps look like "no findings for farm-labour"


def synthesise(round_no: int) -> Decide:
    return Decide(lambda h: Turn([delegate(f"toolu_syn{round_no}", "synthesis",
                                           findings_task("Synthesise and report gaps.", hub_findings(h)))], "tool_use"))


def refine_or_answer(round_no: int) -> Decide:
    def decide(history: list[dict]) -> Turn:
        gaps = last_synthesis_gaps(history)
        if not gaps:
            return Turn([TextBlock(f"Coverage complete after {round_no} synthesis round(s).")], "end_turn")
        if round_no == MAX_ROUNDS:                    # safeguard: never pretend to be complete
            return Turn([TextBlock(f"Partial answer; remaining gaps: {gaps}")], "end_turn")
        return Turn([delegate(f"toolu_fill{round_no}_{i}", f"search_{gap_topic(g).replace('-', '_')}",
                              f"Gap fill: evidence on AI in {gap_topic(g)} only.") for i, g in enumerate(gaps, 1)],
                    "tool_use")
    return Decide(decide)


def coordinator_script() -> list:
    script: list = [Turn([delegate("toolu_r1", "search_crops", "Find evidence on AI in crops."),
                          delegate("toolu_r2", "search_livestock", "Find evidence on AI in livestock.")], "tool_use")]
    for round_no in range(1, MAX_ROUNDS + 1):
        script += [synthesise(round_no), refine_or_answer(round_no)]
    return script


def main(argv: list[str]) -> None:
    coord = Coordinator(research_team())
    result = coord.run("How is AI changing agriculture?", coordinator_script())
    for e in result["trace"]:
        if e["event"] == "delegate" and e["agent"] == "synthesis":
            print(f"[synthesis] gaps={e['gaps']}")
        elif e["event"] == "plan":
            print(f"[plan] {json.dumps(e['delegations'])}")
    print(f"[result] status={result['status']} answer={result['answer']}")


if __name__ == "__main__":
    main(sys.argv[1:])
