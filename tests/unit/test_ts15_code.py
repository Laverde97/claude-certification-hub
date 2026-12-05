"""TS 1.5 executable examples: a teaching model of Agent SDK hooks (mock mode, not the SDK)."""
from __future__ import annotations

import contextlib
import io
import sys

import pytest

from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_1_5 import ex1_normalise_results, ex2_block_and_redirect, ex3_hook_vs_prompt, ex4_failure_modes  # noqa: E402
from ccar_f.ts_1_5.hooks import Agent, HookMatcher, block_large_refunds, normalise_mcp_output, to_iso  # noqa: E402

EXAMPLES = [ex1_normalise_results, ex2_block_and_redirect, ex3_hook_vs_prompt, ex4_failure_modes]
REFUND = ("mcp__payments__process_refund", {"order_id": "BR-7003", "amount": 950.0})


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


def test_post_tool_use_normalises_what_the_model_sees_not_the_tool():
    agent = Agent(hooks={"PostToolUse": [HookMatcher("^mcp__", [normalise_mcp_output])]})
    agent.run("q", ex1_normalise_results.script())
    order, shipment = agent.seen_by_model
    assert order["created"] == "2026-03-20T10:40:00+00:00" and order["status"] == "shipped" and order["total"] == 180.0
    assert shipment["shipped_at"] == "2026-03-21T19:05:00+00:00" and shipment["status"] == "in_transit"
    raw = Agent()
    raw.run("q", ex1_normalise_results.script())
    assert raw.seen_by_model[0]["status"] == 3                     # without the hook the raw shape reaches the model


def test_to_iso_handles_unix_and_offsets():
    assert to_iso(0) == "1970-01-01T00:00:00+00:00"
    assert to_iso("2026-03-21T14:05:00-05:00") == "2026-03-21T19:05:00+00:00"


def test_pre_tool_use_deny_blocks_before_execution_and_redirects():
    agent = Agent(hooks=ex2_block_and_redirect.HOOKS)
    agent.run("q", ex2_block_and_redirect.large_refund())
    assert agent.executed == ["escalate_to_human"]
    content, is_error = Agent(hooks=ex2_block_and_redirect.HOOKS).call_tool(*REFUND, "x")
    assert is_error and "need a human" in content["error"]


def test_refund_hook_fails_closed_on_missing_or_invalid_amount():
    for tool_input in ({}, {"amt": 950.0}, {"amount": "950"}, {"amount": True}, {"amount": float("nan")},
                       {"amount": float("-inf")}, {"amount": -50.0}, {"amount": 0}):
        out = block_large_refunds({"tool_input": tool_input}, "x", None)
        assert out["hookSpecificOutput"]["permissionDecision"] == "deny", tool_input


def test_hook_returns_no_decision_within_the_limit():
    assert block_large_refunds({"tool_input": {"amount": 180.0}}, "x", None) == {}
    agent = Agent(hooks=ex2_block_and_redirect.HOOKS)
    agent.run("q", ex2_block_and_redirect.small_refund())
    assert agent.executed == ["mcp__payments__process_refund"]


def test_prompt_only_rule_does_not_stop_the_call():
    agent = Agent()
    agent.run("q", ex3_hook_vs_prompt.run())
    assert "mcp__payments__process_refund" in agent.executed


def test_failure_modes():
    m = lambda matcher, hooks, **kw: {"PreToolUse": [HookMatcher(matcher, hooks, **kw)]}
    assert ex4_failure_modes.outcome(m(REFUND[0], [ex4_failure_modes.buggy])) == "executed"            # fail open
    assert ex4_failure_modes.outcome(m(REFUND[0], [ex4_failure_modes.buggy], on_failure="block")) == "blocked"
    assert ex4_failure_modes.outcome(m("mcp__payments", [block_large_refunds])) == "executed"          # exact string
    assert ex4_failure_modes.outcome(m("^mcp__payments__", [block_large_refunds])) == "blocked"        # regex
    assert ex4_failure_modes.outcome(m("*", [ex4_failure_modes.allow_all, block_large_refunds])) == "blocked"  # deny wins


def test_matcher_rules():
    assert HookMatcher("Write|Edit", []).matches("Edit") and not HookMatcher("Write|Edit", []).matches("Editor")
    assert HookMatcher("^mcp__", []).matches("mcp__orders__get_order")
    assert HookMatcher(None, []).matches("anything")


@pytest.mark.parametrize("module", EXAMPLES, ids=lambda m: m.__name__.rsplit(".", 1)[-1])
def test_examples_are_deterministic(module):
    assert run_main(module) == run_main(module)
