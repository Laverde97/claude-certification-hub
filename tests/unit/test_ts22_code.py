"""TS 2.2 executable examples: structured MCP-style error responses, a mock agent policy, local recovery (teaching model)."""
from __future__ import annotations

import contextlib
import io
import json
import sys

import pytest

from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_2_2 import (ex1_generic_vs_structured, ex2_categories_and_lint, ex3_local_recovery,  # noqa: E402
                           ex4_empty_vs_failure)
from ccar_f.ts_2_2.agent import decide, run_call  # noqa: E402
from ccar_f.ts_2_2.errors import (CATEGORIES, error_result, generic_error, lint_error_payload, parse,  # noqa: E402
                                  success)
from ccar_f.ts_2_2.mock_server import MockServer  # noqa: E402
from ccar_f.ts_2_2.recovery import abort_on_first_error, run_batch, swallow_failures  # noqa: E402

EXAMPLES = [ex1_generic_vs_structured, ex2_categories_and_lint, ex3_local_recovery, ex4_empty_vs_failure]


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


def test_results_have_the_call_tool_result_shape():
    for result in (success({"a": 1}), generic_error(), error_result("transient", "timeout")):
        assert set(result) == {"isError", "content"} and result["content"][0]["type"] == "text"
    assert generic_error()["isError"] is True and parse(generic_error()) == (True, None)
    assert parse(success({"count": 0})) == (False, {"count": 0})


def test_only_transient_errors_default_to_retryable():
    assert {k for k, v in CATEGORIES.items() if v} == {"transient"}
    for category in CATEGORIES:
        assert json.loads(error_result(category, "x")["content"][0]["text"])["isRetryable"] is CATEGORIES[category]


@pytest.mark.parametrize("tool,args,category,action", [
    ("lookup_order", {"order_id": "ORD-1002"}, "transient", "retry"),
    ("lookup_order", {"order_id": "1001"}, "validation", "correct_input"),
    ("process_refund", {"order_id": "ORD-1003", "amount": 640.0}, "business", "explain_to_customer"),
    ("lookup_order", {"order_id": "ORD-2001"}, "permission", "escalate"),
])
def test_policy_reads_the_category(tool, args, category, action):
    result = MockServer().call(tool, args)
    assert parse(result)[1]["errorCategory"] == category
    assert decide(result, attempt=1).action == action


def test_structured_agent_never_wastes_calls_and_generic_blind_retry_does():
    wasted = {}
    for label, mode, policy in (("structured", "structured", "structured"), ("blind", "generic", "blind")):
        total = 0
        for tool, args in (("lookup_order", {"order_id": "1001"}), ("lookup_order", {"order_id": "ORD-2001"}),
                           ("process_refund", {"order_id": "ORD-1003", "amount": 640.0})):
            server = MockServer(mode)
            run_call(server, tool, args, policy)
            total += server.calls - 1
        wasted[label] = total
    assert wasted == {"structured": 0, "blind": 6}


def test_business_error_carries_a_safe_customer_message_and_is_not_retried():
    server = MockServer()
    out = run_call(server, "process_refund", {"order_id": "ORD-1003", "amount": 640.0})
    assert server.calls == 1 and out.decision.action == "explain_to_customer"
    assert "colleague" in out.message and not lint_error_payload(parse(server.call("process_refund", {"order_id": "ORD-1003", "amount": 640.0}))[1])


def test_giving_up_abandons_a_recoverable_failure():
    server = MockServer("generic")
    run_call(server, "lookup_order", {"order_id": "ORD-1002"}, "giveup")
    assert server.truth == ["transient"]
    assert run_call(MockServer(), "lookup_order", {"order_id": "ORD-1002"}).decision.action == "use"


def test_lint_catches_misleading_payloads():
    ok = {"errorCategory": "business", "isRetryable": False, "description": "d", "customerMessage": "A colleague will review it as an exception."}
    assert lint_error_payload(ok) == []
    assert lint_error_payload({**ok, "isRetryable": True})
    assert lint_error_payload({k: v for k, v in ok.items() if k != "customerMessage"}) == ["business error without a customerMessage"]
    assert lint_error_payload({**ok, "customerMessage": "failed on db.internal:5432"})
    assert lint_error_payload({**ok, "errorCategory": "oops"})
    assert lint_error_payload({**ok, "description": " "})


def test_empty_result_differs_from_failures():
    empty = MockServer(session_customer="C-200").call("search_orders", {"customer_id": "C-200"})
    assert parse(empty) == (False, {"count": 0, "customer_id": "C-200", "orders": []})
    assert decide(empty, 1).action == "report_empty"
    down = MockServer(session_customer="C-400").call("search_orders", {"customer_id": "C-400"})
    assert parse(down)[1]["errorCategory"] == "transient"
    swallowed = MockServer("swallow", session_customer="C-400")
    assert run_call(swallowed, "search_orders", {"customer_id": "C-400"}).decision.action == "report_empty"
    assert swallowed.truth == ["transient"]
    assert run_call(MockServer(session_customer="C-400"), "search_orders", {"customer_id": "C-400"}).decision.action == "escalate"


def test_local_recovery_propagates_only_unresolved_with_partial_results_and_attempts():
    batch = ["ORD-1001", "ORD-1002", "ORD-1009", "ORD-2001", "my last order"]
    report = run_batch(MockServer(), "lookup_order", "order_id", batch)
    assert report["status"] == "partial" and report["coverage"] == "2 of 5"
    assert [c["attempts"] for c in report["completed"]] == [1, 2]
    assert [(u["input"], u["errorCategory"], len(u["attempted"])) for u in report["unresolved"]] == [
        ("ORD-1009", "transient", 3), ("ORD-2001", "permission", 1), ("my last order", "validation", 1)]
    assert abort_on_first_error(MockServer(), "lookup_order", "order_id", batch)["completed"] == []
    swallowed = swallow_failures(MockServer(), "lookup_order", "order_id", batch)
    assert swallowed["status"] == "complete" and swallowed["coverage"] == "1 of 5"
    assert run_batch(MockServer(), "lookup_order", "order_id", ["ORD-1001"])["status"] == "complete"


@pytest.mark.parametrize("module", EXAMPLES, ids=lambda m: m.__name__.rsplit(".", 1)[-1])
def test_examples_are_deterministic(module):
    assert run_main(module) == run_main(module)
