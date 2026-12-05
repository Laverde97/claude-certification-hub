"""TS 4.4 executable examples: validation, follow-up, retry policies, self-checks and dismissals (teaching model)."""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import pytest
from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_4_4 import ex1_followup, ex2_limits, ex3_selfcheck, ex4_dismissals  # noqa: E402
from ccar_f.ts_4_4.checks import check, retry_can_help  # noqa: E402
from ccar_f.ts_4_4.corpus import CORPUS, FIXABLE  # noqa: E402
from ccar_f.ts_4_4.extractor import build_followup, extract, first_attempt, render_followup  # noqa: E402
from ccar_f.ts_4_4.findings import findings, next_step, rates  # noqa: E402
from ccar_f.ts_4_4.loop import run, summary, unfaithful  # noqa: E402

MODULES = [ex1_followup, ex2_limits, ex3_selfcheck, ex4_dismissals]


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


def test_only_the_complete_follow_up_repairs_in_the_mock():
    for variant in ex1_followup.VARIANTS:
        passed = sum(not check(ex1_followup.second_attempt(d, variant)) for d in FIXABLE)
        assert passed == (4 if variant == "document + failed extraction + errors" else 0), variant


def test_the_message_carries_document_extraction_and_errors():
    previous = first_attempt("A-02")
    text = render_followup(build_followup(CORPUS["A-02"]["source"], previous, check(previous)))
    assert CORPUS["A-02"]["source"] in text and '"issue_date": "3 May 2026"' in text
    assert "- issue_date: '3 May 2026' is not YYYY-MM-DD" in text


def test_each_planted_fault_has_its_own_error_codes():
    codes = {d: [e["code"] for e in check(first_attempt(d))] for d in CORPUS}
    assert codes == {"A-01": [], "A-02": ["format"], "A-03": ["placement", "placement"], "A-04": ["sum"],
                     "A-05": ["type", "type"], "A-06": ["missing"], "A-07": ["sum", "conflict"], "A-08": []}


def test_retry_rule():
    for doc_id, expected in (("A-02", True), ("A-04", True), ("A-06", False), ("A-07", False)):
        x = first_attempt(doc_id)
        assert any(retry_can_help(e, x, CORPUS[doc_id]["source"]) for e in check(x)) is expected, doc_id
    overlooked = {**first_attempt("A-01"), "po_number": None}
    assert retry_can_help(check(overlooked)[0], overlooked, CORPUS["A-01"]["source"])


@pytest.mark.parametrize("policy,nullable,calls,accepted,review,wrong", [
    ("blind", False, 14, 8, 0, 2), ("blind", True, 15, 7, 1, 1), ("classified", True, 12, 6, 2, 0),
])
def test_policy_counts(policy, nullable, calls, accepted, review, wrong):
    s = summary([run(d, policy, nullable=nullable) for d in CORPUS])
    assert s == {"calls": calls, "accepted": accepted, "review": review, "accepted_but_wrong": wrong}


def test_blind_pressure_invents_and_alters():
    invented = run("A-06", "blind", nullable=False)
    assert unfaithful(invented) and invented["extraction"]["po_number"] == "PO-0001"
    altered = run("A-07", "blind")
    assert unfaithful(altered) and [x["amount"] for x in altered["extraction"]["line_items"]] == [300.0, 200.0]


def test_a_follow_up_without_new_information_changes_nothing():
    previous = first_attempt("A-06")
    request = build_followup(CORPUS["A-06"]["source"], previous, check(previous))
    assert extract("A-06", request)["po_number"] is None


def test_arithmetic_slip_is_caught_and_consistent_misreading_passes():
    slip = {**first_attempt("A-01"), "calculated_total": 190.0}
    assert [e["code"] for e in check(slip)] == ["arithmetic"]
    out = run_main(ex3_selfcheck)
    assert "errors: [] -> accept" in out
    assert "A-04: stated 200.00, calculated 150.00, conflict_detected False -> retry" in out
    assert "A-07: stated 500.00, calculated 480.00, conflict_detected True -> review" in out


def test_dismissals_by_pattern_separate_what_category_mixes():
    items = findings()
    by_pattern = rates(items, "detected_pattern")
    assert by_pattern["bare-except"] == (2, 20) and by_pattern["except-that-reraises"] == (12, 15)
    assert rates(items, "category")["error-handling"] == (14, 35)
    assert next_step(2, 2) == "too few to judge" and next_step(1, 10) == "keep"
    assert next_step(5, 10) == "read a sample of the dismissals"


@pytest.mark.parametrize("module", MODULES)
def test_examples_run_and_are_deterministic(module):
    a = run_main(module)
    assert a and a == run_main(module)


def test_code_is_standard_library_only_and_makes_no_calls():
    import ccar_f.ts_4_4 as pkg
    for f in Path(pkg.__file__).parent.glob("*.py"):
        text = f.read_text(encoding="utf-8")
        for banned in ("import subprocess", "import socket", "urllib", "import requests", "http.client", "os.system", "import random", "anthropic", "open("):
            assert banned not in text, f"{f.name} uses {banned}"
