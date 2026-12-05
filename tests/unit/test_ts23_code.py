"""TS 2.3 executable examples: role-scoped manifests, constrained tools, tool_choice semantics (teaching model)."""
from __future__ import annotations

import contextlib
import io
import sys

import pytest

from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_2_3 import (choice, ex1_manifests_audit, ex2_selection, ex3_constrained_and_cross_role,  # noqa: E402
                           ex4_tool_choice)
from ccar_f.ts_2_3.catalog import ALL_TOOLS, MAX_ROLE_TOOLS, ROLE_MANIFESTS, audit  # noqa: E402
from ccar_f.ts_2_3.constrained import fetch_url, load_document  # noqa: E402
from ccar_f.ts_2_3.pipeline import run_document  # noqa: E402
from ccar_f.ts_2_3.scoped import route_verification, verify_fact  # noqa: E402
from ccar_f.ts_2_3.selection import illustrative_error_rate, run, scoped, unscoped  # noqa: E402

EXAMPLES = [ex1_manifests_audit, ex2_selection, ex3_constrained_and_cross_role, ex4_tool_choice]


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


def test_role_manifests_audit_clean_and_the_full_set_does_not():
    for role, manifest in ROLE_MANIFESTS.items():
        assert audit(role, manifest) == [] and len(manifest) <= MAX_ROLE_TOOLS
    findings = audit("synthesis_agent", ALL_TOOLS)
    assert any("web_search" in f for f in findings) and any("generic tool: fetch_url" in f for f in findings)
    assert len(findings) == 11 and findings.count("generic tool: run_shell accepts almost any input") == 1
    assert not any("run_shell belongs" in f for f in findings)
    assert "traversal" in load_document("https://reports.example.org/x/../y.pdf")["description"]
    assert audit("synthesis_agent", ("write_report", "fetch_url")) == [
        "generic tool: fetch_url accepts almost any input", "out-of-role tool: fetch_url belongs to search_agent"]


def test_cross_role_tools_are_limited_to_the_declared_role():
    assert audit("synthesis_agent", ("verify_fact",)) == []
    assert audit("document_agent", ("verify_fact",)) == ["out-of-role tool: verify_fact belongs to search_agent"]


def test_scoped_manifests_remove_misuse_and_route_the_out_of_role_task():
    scoped_outcomes = [o for _, _, o in run(scoped)]
    assert scoped_outcomes.count("misuse") == 0 and scoped_outcomes.count("routed") == 1
    full = [o for _, _, o in run(unscoped)]
    assert full.count("misuse") == 2 and full.count("wrong-tool") == 1


def test_illustrative_curve_is_monotonic_and_capped():
    rates = [illustrative_error_rate(n) for n in (1, 4, 8, 13, 30, 500)]
    assert rates == sorted(rates) and rates[0] == rates[1] and rates[-1] == 0.6


@pytest.mark.parametrize("url,ok", [
    ("https://docs.example.com/a/b.pdf", True), ("https://reports.example.org/x.md", True),
    ("http://docs.example.com/a.pdf", False), ("file:///etc/passwd", False), ("https://evil.example.net/a.pdf", False),
    ("https://docs.example.com/login", False), ("https://u:***@docs.example.com/a.pdf", False),
    ("https://docs.example.com:8443/a.pdf", False), ("https://reports.example.org/x/../y.pdf", False),
])
def test_load_document_validates_and_fetch_url_accepts_everything(url, ok):
    assert fetch_url(url)["isError"] is False
    result = load_document(url)
    assert (not result["isError"]) is ok
    if not ok:
        assert result["errorCategory"] == "validation" and result["isRetryable"] is False and result["hint"]


def test_verify_fact_is_scoped_and_complex_cases_go_to_the_coordinator():
    assert verify_fact("stat-17", 12)["status"] == "confirmed" and verify_fact("stat-17", 3)["status"] == "contradicted"
    assert verify_fact("nope", 1)["isError"] is True
    assert route_verification({"claim_id": "stat-17", "value": 12})["route"] == "verify_fact"
    for request in ({"claim_id": "nope", "value": 1}, {"claim_id": "stat-17", "value": 1, "needs_new_sources": True},
                    {"claim_id": "stat-17", "value": 1, "needs_calculation": True},
                    {"claim_id": "stat-17", "claims": ["stat-17", "stat-23"], "value": 1}):
        handoff = route_verification(request)
        assert handoff["route"] == "coordinator" and handoff["handoff"]["reason"]


TOOLS = ["a", "b"]


def test_tool_choice_semantics():
    chat = {"text": "hello", "any_pick": "b"}
    assert choice.respond(chat, TOOLS, choice.auto())["stop_reason"] == "end_turn"
    assert choice.respond(chat, TOOLS, choice.any_())["content"][0]["name"] == "b"
    assert choice.respond(chat, TOOLS, choice.tool("a"))["content"][0]["name"] == "a"
    assert choice.respond({"tool": "b"}, TOOLS, choice.none())["stop_reason"] == "end_turn"
    for tc in (choice.auto(), choice.any_(), choice.tool("a"), choice.none()):
        assert choice.validate_response(tc, TOOLS, choice.respond(chat, TOOLS, tc)) == []


def test_validator_flags_responses_that_break_the_request():
    assert choice.validate_response(choice.any_(), TOOLS, choice.text("x"))
    assert choice.validate_response(choice.tool("a"), TOOLS, choice.call("b"))
    assert choice.validate_response(choice.none(), TOOLS, choice.call("a"))
    assert choice.validate_response(choice.auto(), TOOLS, choice.call("zzz")) == ["unknown tool 'zzz'"]


def test_documented_restrictions_on_forced_choices():
    assert choice.request_error("Claude Sonnet 5.5", choice.any_())
    assert choice.request_error("Claude Opus 5", choice.tool("a"), {"type": "enabled"})
    assert choice.request_error("Claude Opus 5", choice.tool("a"), {"type": "adaptive"}) is None
    assert choice.request_error("Claude Sonnet 5.5", choice.auto()) is None


def test_forced_first_guarantees_order_and_neither_auto_nor_any_does():
    result = {m: {d: run_document(d, m) for d in ("doc-1", "doc-2", "doc-3")} for m in ("auto", "any", "forced_first")}
    assert [r["enriched_without_metadata"] for r in result["auto"].values()] == [False, True, False]
    assert result["auto"]["doc-3"]["no_tool_called"]
    assert [r["enriched_without_metadata"] for r in result["any"].values()] == [False, True, True]
    assert all(r["finished"] and r["calls"] == ["extract_metadata", "enrich_entities"] for r in result["forced_first"].values())
    assert result["forced_first"]["doc-1"]["turn_choices"][:2] == ["tool:extract_metadata", "auto"]


def test_forcing_every_turn_never_finishes():
    r = run_document("doc-1", "forced_always")
    assert r["finished"] is False and r["calls"] == ["extract_metadata"] * 4


@pytest.mark.parametrize("module", EXAMPLES, ids=lambda m: m.__name__.rsplit(".", 1)[-1])
def test_examples_are_deterministic(module):
    assert run_main(module) == run_main(module)
