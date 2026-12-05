"""TS 1.3 executable examples: subagent configuration, context passing, spawning, forks (mock mode only)."""
from __future__ import annotations

import contextlib
import io
import json
import sys

import pytest

from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_1_2.orchestration import Coordinator, research_team  # noqa: E402
from ccar_f.ts_1_3 import (ex1_agent_definitions, ex2_context_passing, ex3_parallel_spawning,  # noqa: E402
                           ex4_fork_sessions, ex5_coordinator_prompts)
from ccar_f.ts_1_3.subagents import (AgentDefinition, CoordinatorOptions, ParallelCoordinator, SessionStore,  # noqa: E402
                                     cited_claims, effective_tools, lint_agent, load_findings, prose_payload,
                                     structured_payload, synthesise)

EXAMPLES = [ex1_agent_definitions, ex2_context_passing, ex3_parallel_spawning, ex4_fork_sessions, ex5_coordinator_prompts]


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


def test_spawning_requires_the_spawning_tool_under_the_guide_model():
    assert not CoordinatorOptions(["Read"]).can_spawn()
    assert CoordinatorOptions(["Read", "Agent"]).can_spawn()
    assert CoordinatorOptions(["Task"]).can_spawn()          # the exam guide's name (X-01)


def test_omitted_tools_inherit_everything_and_are_flagged():
    available = ex1_agent_definitions.AVAILABLE
    helper = ex1_agent_definitions.BAD["helper"]
    assert effective_tools(helper, available) == available
    issues = lint_agent("helper", helper, available)
    assert len(issues) == 3
    for name, d in ex1_agent_definitions.GOOD.items():
        assert lint_agent(name, d, available) == [], name
        assert "Agent" not in effective_tools(d, available)


def test_only_structured_handoffs_preserve_attribution():
    findings = load_findings()
    assert cited_claims(synthesise(prose_payload(findings))) == 0
    structured = synthesise(structured_payload(findings))
    assert cited_claims(structured) == len(findings)
    assert [c["page"] for c in structured] == [None, 7, None, 12]   # metadata survives the handoff


def test_task_is_self_contained():
    task = ex5_coordinator_prompts.GOAL_BASED
    payload = json.loads(task.split("(complete, structured): ", 1)[1].split("\nReturn:")[0])
    assert {"claim", "doc_id", "url", "page"} == set(payload[0])


def test_parallel_spawning_runs_one_turn_concurrently_and_keeps_order():
    coord = ParallelCoordinator(research_team())
    result = coord.run("q", ex3_parallel_spawning.one_response())
    assert result["status"] == "completed"
    agents = [e["agent"] for e in coord.trace if e["event"] == "delegate"]
    assert agents == ["search_crops", "search_livestock", "search_supply_chain", "search_farm_labour", "synthesis"]   # deterministic order
    results = coord.last_requests[1]["messages"][-1]["content"]
    assert [r["tool_use_id"] for r in results] == ["toolu_p1", "toolu_p2", "toolu_p3", "toolu_p4"]


def test_one_response_beats_one_delegation_per_turn():
    assert ex3_parallel_spawning.measure(ParallelCoordinator, ex3_parallel_spawning.one_response(), True) == (3, 50.0)
    assert ex3_parallel_spawning.measure(Coordinator, ex3_parallel_spawning.one_per_turn(), False) == (6, 140.0)


def test_parallel_coordinator_really_runs_the_calls_concurrently():
    """A barrier for 4 parties only opens if the four subagent runs overlap in time."""
    import threading
    team = research_team()
    barrier = threading.Barrier(4, timeout=5)
    for name in ("search_crops", "search_livestock", "search_supply_chain", "search_farm_labour"):
        original = team[name].run
        def run(task, client=None, _orig=original):
            barrier.wait()          # raises BrokenBarrierError (-> test failure) if calls were serial
            return _orig(task, client)
        team[name].run = run
    coord = ParallelCoordinator(team)
    coord.run("q", ex3_parallel_spawning.one_response())
    assert [e["status"] for e in coord.trace if e["event"] == "delegate"] == ["ok"] * 5


def test_fork_copies_history_and_leaves_the_original_unchanged():
    store = SessionStore()
    base = ex4_fork_sessions.baseline(store)
    before = json.dumps(store.sessions[base])
    a, b = store.resume(base, fork_session=True), store.resume(base, fork_session=True)
    ex4_fork_sessions.explore(store, a, "strategy pattern")
    ex4_fork_sessions.explore(store, b, "rules table")
    assert len({base, a, b}) == 3 and json.dumps(store.sessions[base]) == before
    assert store.sessions[a][:3] == store.sessions[b][:3] == store.sessions[base]   # shared baseline
    assert not ex4_fork_sessions.leaked(store.sessions[b], "strategy pattern")
    assert store.resume(base) == base                                               # no fork: same session


def test_goal_based_prompt_passes_every_check():
    assert all(ex5_coordinator_prompts.review(ex5_coordinator_prompts.GOAL_BASED).values())
    assert not any(ex5_coordinator_prompts.review(ex5_coordinator_prompts.PROCEDURAL).values())


@pytest.mark.parametrize("module", EXAMPLES, ids=lambda m: m.__name__.rsplit(".", 1)[-1])
def test_examples_are_deterministic(module):
    assert run_main(module) == run_main(module)
