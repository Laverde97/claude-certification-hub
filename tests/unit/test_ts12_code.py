"""TS 1.2 executable examples: hub-and-spoke orchestration (mock mode only)."""
from __future__ import annotations

import contextlib
import io
import json
import sys

import pytest

from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_1_2 import ex1_hub_and_spoke, ex2_dynamic_selection, ex3_iterative_refinement, ex4_errors_observability, ex5_antipatterns  # noqa: E402
from ccar_f.ts_1_2.orchestration import FINDINGS_MARKER, TOPICS, Coordinator, Subagent, SubagentError, claims_for, findings_task, research_team  # noqa: E402

EXAMPLES = [ex1_hub_and_spoke, ex2_dynamic_selection, ex3_iterative_refinement, ex4_errors_observability, ex5_antipatterns]


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


def test_subagents_start_from_an_isolated_context():
    """Checked on what the model RECEIVED: the subagent's first request holds only its task."""
    team = research_team()
    coord = Coordinator(team)
    coord.run("q", ex1_hub_and_spoke.coordinator_script())
    first = team["search_livestock"].last_requests[0]["messages"]
    assert len(first) == 1 and first[0]["role"] == "user"
    assert first[0]["content"][0]["text"] == "Find evidence on AI in livestock."
    # Meanwhile the coordinator's own history was already longer: nothing of it was passed on.
    assert len(coord.last_requests[1]["messages"]) == 3
    assert "AI in livestock" not in json.dumps(team["search_farm_labour"].last_requests[0]["messages"])


def test_synthesis_task_is_aggregated_from_results_received_through_the_hub():
    class DroppingCoordinator(Coordinator):           # a hub that loses the search results
        def _delegate(self, block):
            res = super()._delegate(block)
            if block.name != "delegate_synthesis":
                res["content"] = json.dumps({"findings": [], "gaps": []})
            return res

    ok = Coordinator(research_team())
    ok.run("q", ex1_hub_and_spoke.coordinator_script())
    lossy = DroppingCoordinator(research_team())
    lossy.run("q", ex1_hub_and_spoke.coordinator_script())
    gaps = lambda c: [e["gaps"] for e in c.trace if e.get("agent") == "synthesis"]
    assert gaps(ok) == [0] and gaps(lossy) == [1]     # lossy: "no findings were provided"
    synth_task = ok.subagents["synthesis"].last_requests[0]["messages"][0]["content"][0]["text"]
    assert sorted({f["source_id"] for f in json.loads(synth_task.split(FINDINGS_MARKER, 1)[1])}) == ["S1", "S2", "S3", "S4", "S5"]


def test_internal_metadata_is_not_sent_to_the_coordinator_model():
    coord = Coordinator(research_team())
    coord.run("q", ex1_hub_and_spoke.coordinator_script())
    assert "_context_messages" not in json.dumps(coord.last_requests)


def test_subagent_failures_are_always_structured():
    from ccar_f.ts_1_1.mock_client import TextBlock, ToolUseBlock, Turn
    def agent(script, tools=("search_corpus",), **kw):
        return Subagent("x", "d", "s", tools, lambda task: script, **kw)
    loop = [Turn([ToolUseBlock(f"t{i}", "search_corpus", {"topic": "livestock"})], "tool_use") for i in range(5)]
    cases = [
        (agent(loop, max_turns=3), "turn limit"),
        (agent([Turn([ToolUseBlock("t1", "delete_everything", {})], "tool_use")]), "not available"),
        (agent([Turn([TextBlock("Here is my report: all good")], "end_turn")]), "not valid JSON"),
        (agent([Turn([TextBlock("cut")], "max_tokens")]), "unexpected stop_reason"),
    ]
    for sub, message in cases:
        with pytest.raises(SubagentError, match=message):
            sub.run("task")


def test_coordinator_never_treats_other_stop_reasons_as_tool_calls():
    from ccar_f.ts_1_1.mock_client import TextBlock, Turn
    result = Coordinator(research_team()).run("q", [Turn([TextBlock("…")], "max_tokens")])
    assert result["status"] == "needs_human" and result["stop_reason"] == "max_tokens"


def test_synthesis_only_sees_findings_passed_in_its_task():
    synth = research_team()["synthesis"]
    blind = synth.run("Synthesise the findings above.")
    assert "cannot see the coordinator" in blind["gaps"][0]
    informed = synth.run(findings_task("Synthesise.", [c for t in TOPICS for c in claims_for(t)]))
    assert informed["gaps"] == [] and informed["findings"][0]["source_ids"] == ["S1", "S2", "S3", "S4", "S5"]


def test_hub_and_spoke_routes_everything_through_the_coordinator():
    coord = Coordinator(research_team())
    result = coord.run("q", ex1_hub_and_spoke.coordinator_script())
    assert result["status"] == "completed"
    plans = [e for e in result["trace"] if e["event"] == "plan"]
    assert plans[0]["delegations"] == ["search_crops", "search_livestock", "search_supply_chain", "search_farm_labour"]
    assert sum(e["event"] == "delegate" for e in result["trace"]) == 5


def test_dynamic_selection_costs_less_for_narrow_questions():
    assert ex2_dynamic_selection.run(ex2_dynamic_selection.dynamic_narrow()) == (1, 2)
    assert ex2_dynamic_selection.run(ex2_dynamic_selection.full_pipeline("x")) == (5, 3)


def test_iterative_refinement_closes_the_reported_gaps():
    coord = Coordinator(research_team())
    result = coord.run("q", ex3_iterative_refinement.coordinator_script())
    gaps = [e["gaps"] for e in coord.trace if e["event"] == "delegate" and e["agent"] == "synthesis"]
    assert gaps == [2, 0]
    plans = [e["delegations"] for e in coord.trace if e["event"] == "plan"]
    assert plans[2] == ["search_supply_chain", "search_farm_labour"]     # re-delegation = exactly the reported gaps
    assert result["answer"].startswith("Coverage complete")


def test_refinement_round_limit_states_remaining_gaps():
    team = research_team()
    from ccar_f.ts_1_1.mock_client import TextBlock, Turn
    empty = json.dumps({"findings": [], "gaps": ["no sources"]})       # farm labour never yields findings
    team["search_farm_labour"].script_for = lambda task: [Turn([TextBlock(empty)], "end_turn")]
    result = Coordinator(team).run("q", ex3_iterative_refinement.coordinator_script())
    assert result["answer"].startswith("Partial answer") and "farm-labour" in result["answer"]


def test_subagent_failure_reaches_the_coordinator_as_structured_error():
    team = research_team(failing={"farm-labour": "timeout"})
    with pytest.raises(SubagentError):
        team["search_farm_labour"].run("x")
    coord = Coordinator(team)
    result = coord.run("q", ex4_errors_observability.coordinator_script())
    err = [e for e in result["trace"] if e.get("status") == "error"]
    assert result["status"] == "completed" and err == [{"event": "delegate", "agent": "search_farm_labour", "status": "error", "failure": "timeout"}]
    assert "Coverage gap" in result["answer"]


def test_error_result_carries_failure_attempt_and_partial_results():
    coord = Coordinator(research_team(failing={"farm-labour": "timeout"}))
    from ccar_f.ts_1_1.mock_client import ToolUseBlock
    res = coord._delegate(ToolUseBlock("toolu_x", "delegate_search_farm_labour", {"task": "Find farm-labour evidence."}))
    body = json.loads(res["content"])
    assert res["is_error"] and set(body) == {"failure", "attempted", "partial_results", "suggestion"}


def test_antipattern_comparison():
    r = ex5_antipatterns.compare()
    assert r["A narrow_decomposition"]["areas_searched"] == 1 and r["A narrow_decomposition"]["synthesis_gaps"] == 3
    assert r["B assumed_inheritance"]["synthesis_gaps"] == 1
    assert r["C correct"] == {"areas_searched": 4, "subagent_failures": 0, "synthesis_gaps": 0}


@pytest.mark.parametrize("module", EXAMPLES, ids=lambda m: m.__name__.rsplit(".", 1)[-1])
def test_examples_are_deterministic(module):
    assert run_main(module) == run_main(module)


def test_mock_responses_are_valid_sdk_messages():
    anthropic = pytest.importorskip("anthropic")
    from anthropic.types import Message
    from ccar_f.ts_1_1.mock_client import MockAnthropic
    from ccar_f.ts_1_1.mock_client import Turn
    for turn in [t for t in ex1_hub_and_spoke.coordinator_script() + ex5_antipatterns.narrow_decomposition() if isinstance(t, Turn)]:
        msg = MockAnthropic([turn]).messages.create(model="claude-opus-5-5", max_tokens=100, messages=[{"role": "user", "content": "x"}])
        Message.model_validate(msg.to_dict())


def test_partial_results_reach_the_coordinator_when_a_subagent_fails_midway():
    from ccar_f.ts_1_1.mock_client import ToolUseBlock
    team = research_team()
    team["search_farm_labour"].fail_after_tool = "timeout after 30 s"
    res = Coordinator(team)._delegate(ToolUseBlock("toolu_x", "delegate_search_farm_labour", {"task": "Find farm-labour evidence."}))
    body = json.loads(res["content"])
    assert res["is_error"] and [r["source_id"] for r in body["partial_results"]] == ["S4"]
