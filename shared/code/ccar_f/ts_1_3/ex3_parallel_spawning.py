"""Example 3 — parallel spawning: several spawning calls in ONE coordinator response.

Run: python3 -m ccar_f.ts_1_3.ex3_parallel_spawning

The same four independent searches followed by one synthesis, delegated two ways:
  * one response with four search delegations (run concurrently), then the synthesis:
    the wait is the slowest search plus the synthesis;
  * one delegation per turn: the search durations add up, and the coordinator pays an
    extra model call per delegation.
Durations are simulated and the wait is COMPUTED from the trace (deterministic); the
concurrent run itself uses a real thread pool (a test proves the calls overlap).
"""
from __future__ import annotations

import sys

from ..ts_1_1.mock_client import TextBlock, Turn
from ..ts_1_2.orchestration import TOPICS, Coordinator, Decide, delegate, findings_task, hub_findings, research_team
from .subagents import ParallelCoordinator, wall_seconds

SECONDS = {"search_crops": 40.0, "search_livestock": 25.0, "search_supply_chain": 30.0, "search_farm_labour": 35.0, "synthesis": 10.0}


def agent(t: str) -> str:
    return f"search_{t.replace('-', '_')}"


def synthesis_then_answer(prefix: str) -> list:
    return [Decide(lambda h: Turn([delegate(f"toolu_{prefix}9", "synthesis",
                                            findings_task("Synthesise. Keep source ids.", hub_findings(h)))], "tool_use")),
            Turn([TextBlock("Synthesis across four areas (S1–S5).")], "end_turn")]


def one_response() -> list:
    return [Turn([delegate(f"toolu_p{i}", agent(t), f"Find evidence on AI in {t}.") for i, t in enumerate(TOPICS, 1)],
                 "tool_use")] + synthesis_then_answer("p")


def one_per_turn() -> list:
    return [Turn([delegate(f"toolu_s{i}", agent(t), f"Find evidence on AI in {t}.")], "tool_use")
            for i, t in enumerate(TOPICS, 1)] + synthesis_then_answer("s")


def measure(coordinator_cls, script, parallel: bool) -> tuple[int, float]:
    coord = coordinator_cls(research_team())
    coord.run("q", script)
    return len(coord.last_requests), wall_seconds(coord.trace, SECONDS, parallel)


def main(argv: list[str]) -> None:
    calls, secs = measure(ParallelCoordinator, one_response(), parallel=True)
    print(f"[one response, 4 delegations] coordinator calls={calls} computed wait={secs:.0f} s")
    calls, secs = measure(Coordinator, one_per_turn(), parallel=False)
    print(f"[one delegation per turn    ] coordinator calls={calls} computed wait={secs:.0f} s")


if __name__ == "__main__":
    main(sys.argv[1:])
