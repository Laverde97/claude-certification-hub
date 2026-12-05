"""TS 1.4 executable examples: enforcement, prerequisites, multi-concern requests, handoffs (mock mode)."""
from __future__ import annotations

import contextlib
import io
import json
import sys
import threading

import pytest

from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_1_4 import ex1_prompt_vs_gate, ex2_prerequisites, ex3_multi_concern, ex4_handoff  # noqa: E402
from ccar_f.ts_1_4 import workflow  # noqa: E402
from ccar_f.ts_1_4.workflow import DATA, HandoffSummary, State, Workflow, compile_handoff, execute, resolve_multi_concern  # noqa: E402

EXAMPLES = [ex1_prompt_vs_gate, ex2_prerequisites, ex3_multi_concern, ex4_handoff]


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


def test_prompt_only_rule_lets_the_unverified_refund_through():
    wf = Workflow(enforce=False)
    wf.run(ex1_prompt_vs_gate.REQUEST, ex1_prompt_vs_gate.prompt_only_run())
    assert wf.state.executed == ["process_refund"] and wf.state.verified_customer_id is None


def test_gate_blocks_until_prerequisites_then_allows():
    wf = Workflow(enforce=True)
    result = wf.run(ex1_prompt_vs_gate.REQUEST, ex1_prompt_vs_gate.gated_run())
    assert [t["status"] for t in wf.trace] == ["blocked", "ok", "ok", "ok"]
    assert wf.state.executed == ["get_customer", "lookup_order", "process_refund"]   # blocked call never ran
    assert result["status"] == "completed"


def test_blocked_call_is_a_structured_error_and_is_never_executed():
    state = State()
    content, is_error = execute("process_refund", {"order_id": "BR-5001", "amount": 1.0}, state, enforce=True)
    assert is_error and content["blocked"] == "process_refund" and len(content["missing_prerequisites"]) == 2
    assert state.executed == []


def test_gate_checks_ownership_from_recorded_facts():
    state = State()
    execute("get_customer", {"email": "ana@example.org"}, state, True)
    execute("lookup_order", {"order_id": "BR-5002"}, state, True)        # belongs to C-200
    content, is_error = execute("process_refund", {"order_id": "BR-5002", "amount": 75.0}, state, True)
    assert is_error and content["missing_prerequisites"] == ["the order does not belong to the verified customer"]


def test_unverified_or_unknown_customer_never_unlocks_refunds():
    for email in ("unknown@example.org", "sam@example.org"):      # not found / found but unverified
        state = State()
        execute("get_customer", {"email": email}, state, True)
        assert state.verified_customer_id is None, email


def test_gate_enforces_order_total_and_agent_limit():
    state = State()
    execute("get_customer", {"email": "ana@example.org"}, state, True)
    execute("lookup_order", {"order_id": "BR-5001"}, state, True)
    content, blocked = execute("process_refund", {"order_id": "BR-5001", "amount": 181.0}, state, True)
    assert blocked and "the amount exceeds the order total" in content["missing_prerequisites"]
    execute("lookup_order", {"order_id": "BR-5003"}, state, True)
    content, blocked = execute("process_refund", {"order_id": "BR-5003", "amount": 950.0}, state, True)
    assert blocked and content["missing_prerequisites"] == ["refunds above 500 need a human: escalate with a handoff summary"]
    assert "process_refund" not in state.executed


def test_resolver_requires_a_verified_customer_and_owned_orders():
    assert resolve_multi_concern("sam@example.org", [{"kind": "address change"}])["customer_id"] is None
    item = resolve_multi_concern("ana@example.org", [{"kind": "damaged item", "order_id": "BR-5002"}])["items"][0]
    assert item["action"] == "ask the customer to confirm the order number"     # BR-5002 belongs to C-200
    assert resolve_multi_concern("ana@example.org", [])["items"] == []


def test_multi_concern_items_run_in_parallel_with_one_shared_fetch(monkeypatch):
    calls = []
    original = workflow.get_customer
    monkeypatch.setattr(workflow, "get_customer", lambda email: calls.append(email) or original(email))
    barrier = threading.Barrier(3, timeout=5)
    inner = workflow.investigate
    monkeypatch.setattr(workflow, "investigate", lambda c, s: (barrier.wait(), inner(c, s))[1])
    result = resolve_multi_concern("ana@example.org", ex3_multi_concern.CONCERNS)
    assert calls == ["ana@example.org"]                     # shared context fetched once
    assert [i["action"] for i in result["items"]] == ["refund", "update address", "award points"]


def test_refund_above_limit_is_escalated():
    assert resolve_multi_concern("ana@example.org", [{"kind": "damaged item", "order_id": "BR-5003"}])["items"][0]["action"].startswith("escalate")


def test_handoff_summary_requires_the_fields_a_human_needs():
    vague = HandoffSummary("", "refund requested, see chat", "", [], None, "")
    assert vague.problems() == ["missing customer_id", "missing root_cause", "missing recommended_action",
                                "missing refund_amount"]


def test_handoff_is_compiled_from_recorded_facts():
    item = {"concern": "damaged item", "order_id": "BR-5003", "finding": "damaged=True"}
    h = compile_handoff("C-100", item, DATA["orders"]["BR-5003"], ["get_customer", "lookup_order"])
    assert h.problems() == [] and h.refund_amount == 950.0 and "damaged=True" in h.root_cause
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        ex4_handoff.main([])
    record = json.loads(out.getvalue().split("[handoff json] ", 1)[1])
    assert record["customer_id"] == "C-100" and record["actions_taken"] == ["ran get_customer", "ran lookup_order"]


@pytest.mark.parametrize("module", EXAMPLES, ids=lambda m: m.__name__.rsplit(".", 1)[-1])
def test_examples_are_deterministic(module):
    assert run_main(module) == run_main(module)


def test_damaged_item_is_refunded_only_when_recorded_as_damaged():
    # BR-5002 belongs to C-200 (Leo) and is not damaged
    item = resolve_multi_concern("leo@example.org", [{"kind": "damaged item", "order_id": "BR-5002"}])["items"][0]
    assert item["action"] == "no refund: the order is not recorded as damaged"
