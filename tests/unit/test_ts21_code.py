"""TS 2.1 executable examples: tool router, renaming and splitting, keyword rules, description linter (teaching model)."""
from __future__ import annotations

import contextlib
import io
import sys

import pytest

from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_2_1 import ex1_misrouting, ex2_rename_and_split, ex3_system_prompt, ex4_description_linter  # noqa: E402
from ccar_f.ts_2_1.catalog import (INTENT_RULE, KEYWORD_RULE, STORE_AFTER, STORE_BEFORE, V0, V1, V2,  # noqa: E402
                                   cases)
from ccar_f.ts_2_1.router import (Tool, audit_rule, check_contract, evaluate, lint_description,  # noqa: E402
                                  lint_overlap, route)

EXAMPLES = [ex1_misrouting, ex2_rename_and_split, ex3_system_prompt, ex4_description_linter]


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


def test_near_identical_descriptions_give_no_basis_for_a_choice():
    counts = evaluate(V0, cases("v0"))["counts"]
    assert counts == {"correct": 0, "WRONG": 0, "ambiguous": 6}
    assert lint_overlap(V0) == [("analyze_content", "analyze_document", 0.6)]


def test_rename_and_split_improve_selection_monotonically():
    c0, c1, c2 = (evaluate(t, cases(v))["counts"] for t, v in ((V0, "v0"), (V1, "v1"), (V2, "v2")))
    assert c0["correct"] < c1["correct"] < c2["correct"] and c2 == {"correct": 6, "WRONG": 0, "ambiguous": 0}
    assert not lint_overlap(V2)


def test_a_word_shared_by_every_tool_does_not_discriminate():
    tools = [Tool("alpha_tool", "Reads the file."), Tool("beta_tool", "Reads the file.")]
    r = route("read the file", tools)
    assert r.ambiguous and r.scores["alpha_tool"] == r.scores["beta_tool"]


def test_keyword_rule_overrides_descriptions_and_audit_finds_it():
    assert evaluate(V2, cases("v2"), (KEYWORD_RULE,))["counts"]["WRONG"] == 2
    assert len(audit_rule(KEYWORD_RULE, cases("v2"))) == 2
    assert evaluate(V2, cases("v2"), (INTENT_RULE,))["counts"] == {"correct": 6, "WRONG": 0, "ambiguous": 0}
    assert audit_rule(INTENT_RULE, cases("v2")) == []


def test_linter_reports_missing_parts_and_accepts_the_rewrite():
    for t in STORE_BEFORE:
        assert lint_description(t)["missing"] == ["inputs", "example", "edge_cases", "boundary"]
    for t in STORE_AFTER + V2[1:]:
        lint = lint_description(t)
        assert lint["missing"] == [] and lint["sentences"] >= 3, t.name


def test_contracts_reject_calls_the_generic_tool_accepts():
    generic = V1[1]
    verify = next(t for t in V2 if t.name == "verify_claim_against_source")
    summarize = next(t for t in V2 if t.name == "summarize_content")
    assert check_contract(generic, {"document_id": "d1"}) == []
    assert check_contract(verify, {"document_id": "d1"}) == ["missing required field 'claim'"]
    assert check_contract(summarize, {"document_id": "d1", "length": "tiny"})
    assert check_contract(summarize, {"document_id": "d1", "length": "short", "x": 1}) == ["unknown field 'x'"]


@pytest.mark.parametrize("module", EXAMPLES, ids=lambda m: m.__name__.rsplit(".", 1)[-1])
def test_examples_are_deterministic(module):
    assert run_main(module) == run_main(module)


def test_exercise_solutions_claims_hold():
    # Intermediate 1: the thin get_weather description lacks three parts; the rewrite lacks none
    thin = Tool("get_weather", "Gets the weather for a place. Takes a location.")
    assert lint_description(thin)["missing"] == ["example", "edge_cases", "boundary"]
    rewrite = Tool("get_weather", "Returns the current temperature, conditions and wind for one place. Input: `location` as a city "
                   "name and country code, such as Lima, PE. Example request: is it raining in Bogotá, CO? Use it for current "
                   "conditions only, not for forecasts; use `get_forecast` for the next seven days. An unknown city returns a "
                   "not found error that lists close matches.")
    assert lint_description(rewrite)["missing"] == []
    # Basic 1 and Basic 2 rewrites pass the linter
    basic1 = [
        "Finds tickets whose title or body matches free text and returns up to 20 matches, each with its ID, title, status and "
        "last update. Input: `query` as plain words, and an optional `status` of open or closed. Example request: find tickets "
        "about login problems this month. Use it when you do not have a ticket ID; if you have one, use `get_ticket` instead. "
        "No matches returns an empty list, not an error.",
        "Returns the full record of one ticket: description, comments, status and assignee. Input: `ticket_id` in the form "
        "TCK-1234, taken from a search result or from the user. Example request: show me TCK-2041. Use it when you have an ID; "
        "to find tickets by topic, use `search_tickets`. An unknown ID returns a not found error, and a ticket in another "
        "team's queue is refused.",
    ]
    basic2 = ("Returns the file and line where a named function, class or constant is defined. Input: `name` as an exact "
              "identifier such as `parse_config`. Example request: where is parse_config defined? Use it to jump to a definition, "
              "not to find every place a word or pattern appears; use `search_code_text` for that. An unknown name returns an "
              "empty result, not an error.")
    for d in basic1 + [basic2]:
        assert lint_description(Tool("t", d))["missing"] == [], d[:40]


def test_advanced_exercise_audit_of_the_original_and_rewritten_rules():
    from ccar_f.ts_2_1.router import KeywordRule
    cases_ = [("I want a refund for order ORD-1", "process_refund"), ("What is your refund policy?", "answer_from_faq"),
              ("Where is my order ORD-2?", "lookup_order"), ("Is it possible to order a replacement card?", "create_replacement"),
              ("It is not urgent, just update my email", "update_contact")]
    originals = [KeywordRule(("refund",), "process_refund"), KeywordRule(("order",), "lookup_order"),
                 KeywordRule(("urgent",), "escalate_to_human")]
    assert [len(audit_rule(r, cases_)) for r in originals] == [1, 2, 1]
    intent = [KeywordRule(("i want a refund", "refund it", "money back"), "process_refund")]
    for rule in intent:
        assert audit_rule(rule, cases_) == []
