"""TS 1.1 executable examples: behaviour, API-contract fidelity and determinism (mock mode only)."""
from __future__ import annotations

import contextlib
import dataclasses
import io
import sys
import time
import typing

import pytest

from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_1_1 import ex1_basic_loop, ex2_multi_tool, ex3_error_handling, ex4_production_loop, ex5_antipatterns  # noqa: E402
from ccar_f.ts_1_1.mock_client import MockAnthropic, MockAPIError, TextBlock, ToolUseBlock, Turn, validate_conversation  # noqa: E402
from ccar_f.ts_1_1.tools import TOOL_DEFINITIONS  # noqa: E402

EXAMPLES = [ex1_basic_loop, ex2_multi_tool, ex3_error_handling, ex4_production_loop, ex5_antipatterns]
ALL_SCRIPTS = {
    "ex1": ex1_basic_loop.SCRIPT, "ex2": ex2_multi_tool.SCRIPT, "ex3": ex3_error_handling.SCRIPT,
    "ex4-healthy": ex4_production_loop.HEALTHY, "ex4-runaway": ex4_production_loop.RUNAWAY,
    "ex5": ex5_antipatterns.script(),
}


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


# --- Fidelity to the real SDK and API ------------------------------------------------------
anthropic = pytest.importorskip("anthropic")


def test_sdk_version_is_the_documented_one():
    assert anthropic.__version__ == "2.14.0"


@pytest.mark.parametrize("name", list(ALL_SCRIPTS))
def test_every_scripted_response_is_a_valid_sdk_message(name):
    from anthropic.types import Message, StopReason
    allowed = set(typing.get_args(StopReason))
    for i, turn in enumerate(ALL_SCRIPTS[name]):
        # Replayed in isolation, so drop the per-turn expectations about earlier tool results.
        client = MockAnthropic([dataclasses.replace(turn, expect=None, needs_max_tokens=0)])
        msg = client.messages.create(model="claude-opus-5-5", max_tokens=100_000, messages=[{"role": "user", "content": "x"}])
        parsed = Message.model_validate(msg.to_dict())
        assert parsed.stop_reason in allowed, (name, i)
        assert [b.type for b in parsed.content] == [b.type for b in msg.content]


def test_tool_result_keys_match_sdk_param_type():
    from anthropic.types import ToolResultBlockParam
    allowed = set(ToolResultBlockParam.__annotations__)
    block = ToolUseBlock("toolu_x", "get_order_status", {"order_id": "BR-9999"})
    result = ex3_error_handling.execute(block, ex3_error_handling.make_registry())
    assert set(result) <= allowed and result["is_error"] is True


def test_tool_definitions_are_valid_json_schema_tools():
    import jsonschema
    for d in TOOL_DEFINITIONS.values():
        assert set(d) == {"name", "description", "input_schema"}
        jsonschema.Draft202012Validator.check_schema(d["input_schema"])
        assert d["input_schema"]["additionalProperties"] is False


# --- The mock enforces the request contract ------------------------------------------------
def _assistant_with_tool(id_="toolu_a"):
    return {"role": "assistant", "content": [ToolUseBlock(id_, "get_order_status", {"order_id": "BR-1042"})]}


def test_contract_missing_tool_result_is_rejected():
    msgs = [{"role": "user", "content": "q"}, _assistant_with_tool(), {"role": "user", "content": "thanks"}]
    with pytest.raises(MockAPIError, match="without a tool_result"):
        validate_conversation(msgs)


def test_contract_tool_results_must_come_first():
    msgs = [{"role": "user", "content": "q"}, _assistant_with_tool(),
            {"role": "user", "content": [{"type": "text", "text": "here"}, {"type": "tool_result", "tool_use_id": "toolu_a", "content": "{}"}]}]
    with pytest.raises(MockAPIError, match="must come first"):
        validate_conversation(msgs)


def test_contract_unknown_or_duplicate_results_and_empty_content():
    base = [{"role": "user", "content": "q"}, _assistant_with_tool()]
    with pytest.raises(MockAPIError, match="unknown"):
        validate_conversation(base + [{"role": "user", "content": [{"type": "tool_result", "tool_use_id": "toolu_a", "content": "{}"},
                                                                     {"type": "tool_result", "tool_use_id": "toolu_zzz", "content": "{}"}]}])
    with pytest.raises(MockAPIError, match="duplicate"):
        validate_conversation(base + [{"role": "user", "content": [{"type": "tool_result", "tool_use_id": "toolu_a", "content": "1"},
                                                                     {"type": "tool_result", "tool_use_id": "toolu_a", "content": "2"}]}])
    with pytest.raises(MockAPIError, match="without tool_use"):
        validate_conversation([{"role": "user", "content": [{"type": "tool_result", "tool_use_id": "toolu_a", "content": "{}"}]}])
    with pytest.raises(MockAPIError, match="empty"):
        validate_conversation([{"role": "user", "content": []}])


def test_consecutive_user_turns_are_merged_like_the_api():
    """Splitting parallel results into two user messages is accepted (the API merges them),
    even though it is discouraged because it reduces parallel tool use."""
    two = {"role": "assistant", "content": [ToolUseBlock("toolu_a", "x", {}), ToolUseBlock("toolu_b", "y", {})]}
    validate_conversation([{"role": "user", "content": "q"}, two,
                           {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "toolu_a", "content": "1"}]},
                           {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "toolu_b", "content": "2"}]}])


# --- Example behaviour -------------------------------------------------------------------
def test_ex1_terminates_on_end_turn_and_pairs_ids():
    client = MockAnthropic(ex1_basic_loop.SCRIPT)
    with contextlib.redirect_stdout(io.StringIO()):
        answer = ex1_basic_loop.run_agent(client, "Where is BR-1042?")
    assert "SH-5501" in answer and client.turns_used == 2
    second_request = client.requests[1]["messages"]
    assert second_request[2]["content"][0]["tool_use_id"] == "toolu_01"


def test_ex2_parallel_calls_answered_in_one_message_and_thinking_preserved():
    client = MockAnthropic(ex2_multi_tool.SCRIPT)
    with contextlib.redirect_stdout(io.StringIO()):
        answer, history = ex2_multi_tool.run_agent(client, "q")
    third_request = client.requests[2]["messages"]
    assert [b["tool_use_id"] for b in third_request[-1]["content"]] == ["toolu_12", "toolu_13"]
    assert third_request[-2]["content"][0]["type"] == "thinking"  # appended back unchanged
    assert "BR-1043" in answer and len(history) == 8


def test_ex3_errors_become_tool_results_and_max_tokens_is_retried():
    client = MockAnthropic(ex3_error_handling.SCRIPT)
    with contextlib.redirect_stdout(io.StringIO()):
        result = ex3_error_handling.run_agent(client, "q")
    assert result["status"] == "completed"
    # call 2 is truncated inside a tool_use, so the same request is retried with twice the room
    assert [r["max_tokens"] for r in client.requests] == [1024, 1024, 2048, 2048, 2048]
    assert client.requests[1]["messages"] == client.requests[2]["messages"]  # truncated turn not appended


@pytest.mark.parametrize("reason,status", [("refusal", "refused"), ("model_context_window_exceeded", "context_exhausted")])
def test_ex3_terminal_stop_reasons(reason, status):
    client = MockAnthropic([Turn([], reason)])
    with contextlib.redirect_stdout(io.StringIO()):
        assert ex3_error_handling.run_agent(client, "q")["status"] == status


def test_ex3_truncated_tool_call_is_never_executed_and_has_a_ceiling():
    client = MockAnthropic([Turn([ToolUseBlock("toolu_t", "get_order_status", {"order_id": "BR-1042"})], "tool_use",
                                 needs_max_tokens=100_000)])
    with contextlib.redirect_stdout(io.StringIO()):
        result = ex3_error_handling.run_agent(client, "q")
    assert result == {"status": "truncated", "text": None}
    assert [r["max_tokens"] for r in client.requests] == [1024, 2048, 4096, 8192]


def test_ex3_truncated_text_is_returned_marked_as_truncated():
    client = MockAnthropic([Turn([TextBlock("A long final answer that does not fit.")], "end_turn", needs_max_tokens=100_000)])
    with contextlib.redirect_stdout(io.StringIO()):
        result = ex3_error_handling.run_agent(client, "q")
    assert result["status"] == "truncated" and result["text"] and len(client.requests) == 1


def test_ex4_healthy_run_completes_via_end_turn():
    loop = ex4_production_loop.AgentLoop(MockAnthropic(ex4_production_loop.HEALTHY), system="s",
                                         tools=ex4_production_loop.support_tools(), clock=ex4_production_loop.FakeClock())
    r = loop.run("q")
    assert (r.status, r.reason, r.model_calls, r.output_tokens) == ("completed", "end_turn", 3, 155)


def test_ex4_safeguards_escalate_instead_of_pretending_success():
    loop = ex4_production_loop.AgentLoop(MockAnthropic(ex4_production_loop.RUNAWAY), system="s",
                                         tools=ex4_production_loop.support_tools(),
                                         budget=ex4_production_loop.LoopBudget(max_model_calls=4),
                                         clock=ex4_production_loop.FakeClock())
    r = loop.run("q")
    assert r.status == "needs_human" and r.text is None and r.model_calls == 4


def test_ex4_wall_clock_and_tool_timeout():
    Budget, Tool = ex4_production_loop.LoopBudget, ex4_production_loop.Tool
    loop = ex4_production_loop.AgentLoop(MockAnthropic(ex4_production_loop.RUNAWAY), system="s",
                                         tools=ex4_production_loop.support_tools(),
                                         budget=Budget(max_seconds=3), clock=ex4_production_loop.FakeClock())
    assert "wall-clock" in loop.run("q").reason

    def slow(**_):
        time.sleep(0.5)
        return {}
    tools = {"get_order_status": Tool(TOOL_DEFINITIONS["get_order_status"], slow)}
    script = [Turn([ToolUseBlock("toolu_s", "get_order_status", {"order_id": "BR-1042"})], "tool_use"),
              Turn([TextBlock("sorry")], "end_turn")]
    loop = ex4_production_loop.AgentLoop(MockAnthropic(script), system="s", tools=tools,
                                         budget=Budget(tool_timeout_seconds=0.05))
    r = loop.run("q")
    timed_out = r.messages[2]["content"][0]
    assert timed_out["is_error"] and "exceeded" in timed_out["content"] and r.status == "completed"


def test_ex4_tool_timeout_bounds_wall_clock_time():
    """Two hung tools under a 0.2 s deadline must not keep the loop waiting for them."""
    Budget, Tool = ex4_production_loop.LoopBudget, ex4_production_loop.Tool

    def hung(**_):
        time.sleep(1.5)
        return {}
    tools = {"get_order_status": Tool(TOOL_DEFINITIONS["get_order_status"], hung),
             "get_shipment": Tool(TOOL_DEFINITIONS["get_shipment"], hung)}
    script = [Turn([ToolUseBlock("toolu_h1", "get_order_status", {"order_id": "BR-1042"}),
                    ToolUseBlock("toolu_h2", "get_shipment", {"shipment_id": "SH-5501"})], "tool_use"),
              Turn([TextBlock("The services are not responding.")], "end_turn")]
    loop = ex4_production_loop.AgentLoop(MockAnthropic(script), system="s", tools=tools,
                                         budget=Budget(tool_timeout_seconds=0.2))
    started = time.monotonic()
    r = loop.run("q")
    elapsed = time.monotonic() - started
    assert elapsed < 1.0, f"loop waited {elapsed:.2f}s for hung tools"
    assert [b["is_error"] for b in r.messages[2]["content"]] == [True, True]


def test_ex5_only_the_stop_reason_loop_is_correct():
    rows = {r["loop"]: r for r in ex5_antipatterns.compare()}
    assert [n for n, r in rows.items() if r["correct"]] == ["D correct"]
    assert rows["B text_means_final"]["model_calls"] == 1
    assert rows["D correct"]["model_calls"] == 4


@pytest.mark.parametrize("module", EXAMPLES, ids=lambda m: m.__name__.rsplit(".", 1)[-1])
def test_examples_are_deterministic(module):
    assert run_main(module) == run_main(module)


def test_ex4_caps_retries_of_a_failing_tool_and_tracks_input_tokens():
    failing = [Turn([ToolUseBlock(f"toolu_f{i}", "get_order_status", {"order_id": "BR-0000"})], "tool_use") for i in range(6)]
    loop = ex4_production_loop.AgentLoop(MockAnthropic(failing), system="s", tools=ex4_production_loop.support_tools(),
                                         clock=ex4_production_loop.FakeClock())
    r = loop.run("q")
    assert r.status == "needs_human" and "failed 3 times" in r.reason and r.model_calls == 3
    assert r.input_tokens > 0
    tight = ex4_production_loop.AgentLoop(MockAnthropic(ex4_production_loop.RUNAWAY), system="s",
                                          tools=ex4_production_loop.support_tools(),
                                          budget=ex4_production_loop.LoopBudget(max_input_tokens=500),
                                          clock=ex4_production_loop.FakeClock())
    assert "input-token budget" in tight.run("q").reason


def test_ex4_truncation_escalation_keeps_evidence():
    script = [Turn([ToolUseBlock("toolu_t", "get_order_status", {"order_id": "BR-1042"})], "tool_use", needs_max_tokens=10**9)]
    r = ex4_production_loop.AgentLoop(MockAnthropic(script), system="s", tools=ex4_production_loop.support_tools()).run("q")
    assert r.status == "needs_human" and any(e["event"] == "truncated" for e in r.trace)
