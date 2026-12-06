"""TS 5.2 executable examples: escalation criteria, proxies, matches, policy gaps, prompt audit and a mock gate."""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import pytest
from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_5_2 import ex1_proxies, ex2_demand, ex3_matches, ex4_policy, ex5_prompt, ex6_gate  # noqa: E402
from ccar_f.ts_5_2.cases import CASES, case  # noqa: E402
from ccar_f.ts_5_2.directory import POLICY, Calls  # noqa: E402
from ccar_f.ts_5_2.gate import can_use_tool, check_question_set  # noqa: E402
from ccar_f.ts_5_2.handoff import bare_note, handoff_note, questions_left_for_person  # noqa: E402
from ccar_f.ts_5_2.matches import discriminating_fields, narrow, pick_first, pick_newest_lease, question_for  # noqa: E402
from ccar_f.ts_5_2.prompt import EXAMPLES, REQUIRED, RULES, THIN_EXAMPLES, audit, render  # noqa: E402
from ccar_f.ts_5_2.triage import by_complexity, by_confidence, by_sentiment, decide, investigate_first  # noqa: E402

MODULES = [ex1_proxies, ex2_demand, ex3_matches, ex4_policy, ex5_prompt, ex6_gate]


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


def test_criteria_match_every_label_and_each_proxy_errs_both_ways():
    assert all(decide(c).action == expected for c, expected in CASES)
    for proxy in (by_sentiment, by_confidence, by_complexity):
        wrong = [(c["id"], proxy(c), expected) for c, expected in CASES if proxy(c) != expected]
        assert any(got == "escalate" for _, got, _ in wrong) and any(got == "resolve" for _, got, _ in wrong)
    out = run_main(ex1_proxies)
    for line in ("criteria   : 11/11 match", "sentiment  : 3/11 match", "confidence : 4/11 match", "complexity : 3/11 match"):
        assert line in out


def test_page_claims_about_which_cases_each_proxy_gets_wrong():
    by_id = {c["id"]: (c, e) for c, e in CASES}
    assert by_sentiment(by_id["c01"][0]) == "escalate" and by_sentiment(by_id["c09"][0]) == "escalate"
    assert by_sentiment(by_id["c11"][0]) == "escalate" == by_confidence(by_id["c11"][0])        # coincidence on c11
    assert by_complexity(by_id["c11"][0]) == "resolve"
    assert by_confidence(by_id["c02"][0]) == "escalate" and by_confidence(by_id["c04"][0]) == "resolve"
    assert by_complexity(by_id["c03"][0]) == "escalate" == by_complexity(by_id["c10"][0])
    assert {i for i, (c, e) in by_id.items() if by_complexity(c) != e} == {"c03", "c04", "c05", "c06", "c07", "c08", "c10", "c11"}


def test_explicit_demand_costs_no_calls_and_investigating_first_costs_three():
    firm = case("d1", "repair_in_unit", 0.0, 0.9, 2, human="firm")
    calls = Calls()
    assert investigate_first(firm, calls).action == "escalate" and len(calls.log) == 3
    assert decide(firm).action == "escalate"
    out = run_main(ex2_demand)
    assert "3 backend calls" in out and "0 backend calls" in out and "turning the offer into a menu" in out and "an extra turn" in out


def test_soft_preference_is_offered_once_then_escalated_and_state_is_what_makes_it_work():
    soft = case("d2", "repair_in_unit", -0.7, 0.8, 2, human="soft")
    assert decide(soft).action == "resolve"
    assert decide(soft, offered_before=True).action == "escalate"
    assert [decide(soft).action for _ in range(3)] == ["resolve"] * 3        # without state the offer repeats
    blocked = case("d3", "own_contractor_work", -0.7, 0.8, 2, human="soft")
    assert decide(blocked).action == "escalate"


def test_policy_states_and_the_no_progress_rule():
    assert POLICY["own_contractor_work"] == "silent" and POLICY["rent_date_shift"] == "needs_exception"
    assert "silent" in decide(case("p1", "own_contractor_work", 0.2, 0.9, 2)).reason
    assert "exception" in decide(case("p2", "rent_date_shift", 0.0, 0.9, 2)).reason
    assert decide(case("p3", "parking_swap", 0.0, 0.9, 6)).action == "resolve"
    assert decide(case("n1", "rent_receipt", 0.0, 0.9, 1, failed=1)).action == "resolve"
    assert decide(case("n2", "rent_receipt", 0.0, 0.9, 1, failed=2)).action == "escalate"


def test_matches_claims_of_the_pages():
    calls = Calls()
    found = calls.find_tenant("A. Mendoza")
    assert len(found) == 2
    assert pick_first(found)["id"] == "T-301" and pick_newest_lease(found)["id"] == "T-418"
    assert discriminating_fields(found) == ["unit", "building", "lease"]
    assert question_for(found) == "Which unit is yours?"
    assert [t["id"] for t in narrow(found, unit="12A")] == ["T-418"]
    twins = [{"unit": "5", "building": "Quay House", "lease": "L-1"}, {"unit": "5", "building": "Mill Court", "lease": "L-2"}]
    assert discriminating_fields(twins) == ["building", "lease"]
    same = [{"unit": "5", "building": "Q", "lease": "L-1"}] * 2
    assert discriminating_fields(same) == [] and "email address or phone number" in question_for(same)
    assert decide(case("m", "repair_in_unit", 0.0, 0.9, 2, matches=2)).action == "ask"
    assert decide(case("m0", "repair_in_unit", 0.0, 0.9, 2, matches=0)).action == "ask"
    out = run_main(ex3_matches)
    assert "WRONG household" in out and "right, by luck" in out and "collected for nothing" in out and "learns two tenants" in out


def test_handoff_note_leaves_nothing_to_ask_and_the_bare_note_leaves_four_questions():
    c = case("p1", "own_contractor_work", 0.2, 0.9, 2, expects="own electrician")
    d = decide(c)
    note = handoff_note(c, d, {"tenant": "T-207"}, ["policy search"])
    assert questions_left_for_person(note) == []
    assert len(questions_left_for_person(bare_note(c))) == 4
    out = run_main(ex4_policy)
    assert "Probably fine" in out and "Yes, you may arrange" in out and "is not allowed" in out and "left to ask: nothing" in out


def test_prompt_audit_claims():
    assert len(REQUIRED) == 7
    assert len(audit(THIN_EXAMPLES)) == 7 and audit(EXAMPLES) == []
    assert len(RULES) == 5 and len(EXAMPLES) == 7
    assert "-> escalate" in render(RULES, EXAMPLES)
    out = run_main(ex5_prompt)
    assert "situations with no example: 7" in out and "examples that teach escalating where the criteria say resolve: 2" in out
    assert "situations with no example: 0" in out


def test_exercise_claims_basic_and_gate():
    # Basic 1
    assert decide(case("a", "repair_in_unit", 0, 0.9, 2, human="firm")).action == "escalate"
    assert decide(case("b", "repair_in_unit", -0.6, 0.9, 1, human="soft")).action == "resolve"
    assert decide(case("b2", "repair_in_unit", -0.6, 0.9, 1, human="soft"), offered_before=True).action == "escalate"
    assert decide(case("c", "own_contractor_work", 0, 0.9, 1)).action == "escalate"
    assert decide(case("d", "repair_in_unit", 0, 0.9, 1, matches=2)).action == "ask"
    assert decide(case("e", "parking_swap", 0, 0.9, 4)).action == "resolve"
    assert decide(case("f", "repair_in_unit", 0, 0.9, 1, failed=2)).action == "escalate"
    # Basic 2
    data = [(-0.8, "resolve"), (-0.6, "escalate"), (-0.1, "escalate"), (0.2, "resolve"), (-0.5, "resolve"), (0.0, "escalate"), (-0.9, "escalate"), (0.3, "resolve")]
    rule = lambda s, t: "escalate" if s < t else "resolve"
    assert sum(rule(s, -0.4) == e for s, e in data) == 4
    assert [i + 1 for i, (s, e) in enumerate(data) if rule(s, -0.4) == "escalate" and e == "resolve"] == [1, 5]
    assert [i + 1 for i, (s, e) in enumerate(data) if rule(s, -0.4) == "resolve" and e == "escalate"] == [3, 6]
    assert sum(rule(s, 0.1) == e for s, e in data) == 6
    # Intermediate 2 and the gate
    assert check_question_set([{"header": "Record", "options": [1, 2]}]) == []
    assert can_use_tool("AskUserQuestion", {"questions": [{"header": "Record", "options": [1, 2]}]}, set(), in_subagent=True)["behavior"] == "deny"
    assert "5 options" in can_use_tool("AskUserQuestion", {"questions": [{"header": "R", "options": list(range(5))}]}, set())["message"]
    assert can_use_tool("read_tickets", {}, {"read_tickets"})["behavior"] == "allow"
    assert can_use_tool("send_notice", {}, {"read_tickets"})["behavior"] == "deny"
    assert check_question_set([{"header": "x" * 13, "options": [1, 2]}]) and check_question_set([]) and check_question_set([{"header": "a", "options": [1]}])


@pytest.mark.parametrize("module", MODULES)
def test_examples_run_and_are_deterministic(module):
    a = run_main(module)
    assert a and a == run_main(module)


def test_code_is_standard_library_only_and_makes_no_calls():
    import ccar_f.ts_5_2 as pkg
    for f in Path(pkg.__file__).parent.glob("*.py"):
        text = f.read_text(encoding="utf-8")
        for banned in ("import subprocess", "import socket", "urllib", "import requests", "http.client", "os.system", "import random", "anthropic", "open("):
            assert banned not in text, f"{f.name} uses {banned}"
