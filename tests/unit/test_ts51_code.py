"""TS 5.1 executable examples: stateless replies, ledger, trimming, position and structured handoffs."""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import pytest
from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_5_1 import ex1_history, ex2_facts, ex3_trim, ex4_position, ex5_handoff  # noqa: E402
from ccar_f.ts_5_1.aggregate import REPORTS, concatenate, skim, structured  # noqa: E402
from ccar_f.ts_5_1.handoff import STRUCTURED, VERBOSE, compare, compare_without_metadata, fit, size as hsize  # noqa: E402
from ccar_f.ts_5_1.history import CASE, TURNS, compact, render, reply, survives, vague_summary  # noqa: E402
from ccar_f.ts_5_1.ledger import Ledger, build_request  # noqa: E402
from ccar_f.ts_5_1.records import clear_old, lookup, size, trim  # noqa: E402

MODULES = [ex1_history, ex2_facts, ex3_trim, ex4_position, ex5_handoff]
CANCEL_FIELDS = ex3_trim.CANCEL_FIELDS


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


def test_reply_uses_only_what_the_request_contains():
    assert reply([{"role": "user", "text": "What is my claim number?"}], "claim number").startswith("I do not have")
    assert reply(TURNS, "claim number") == "Your claim is DW-7731."


def test_vague_compaction_drops_all_four_facts_while_the_full_history_has_them():
    assert all(survives(render(TURNS)).values())
    compacted = compact(TURNS, 2, vague_summary(TURNS))
    assert not any(survives(render(compacted)).values())
    assert reply(compacted, "deposit") == "I do not see a deposit amount."


def test_ledger_block_survives_a_vague_summary_and_prefixes_issues():
    ledger = Ledger()
    ledger.record("repair", "customer", claim=CASE["claim"], deposit_paid=CASE["deposit"])
    ledger.record("billing", "invoice lookup", disputed_amount="118.40")
    request = build_request(ledger, vague_summary(TURNS)["text"], [], "q")
    assert "repair.claim: DW-7731" in request and "billing.disputed_amount: 118.40" in request
    assert request.index("CASE FACTS") < request.index("EARLIER CONVERSATION")
    assert all(survives(request).get(k) for k in ("claim", "deposit"))


def test_ledger_update_replaces_value_and_source():
    ledger = Ledger()
    ledger.record("billing", "invoice lookup", disputed_amount="118.40", status="open")
    ledger.record("billing", "later call", disputed_amount="96.40", status="credit pending")
    text = ledger.render()
    assert "billing.disputed_amount: 96.40 [later call]" in text and "118.40" not in text


def test_advanced_exercise_run_the_ledger():
    ledger = Ledger()
    ledger.record("repair", "customer", deposit_stated="50.00")
    ledger.record("repair", "payment system", deposit_paid="45.00")
    ledger.record("billing", "invoice lookup", disputed_amount="118.40", status="open")
    ledger.record("billing", "customer", amount_stated="80.00")
    ledger.record("billing", "later invoice lookup", disputed_amount="96.40", status="credit pending")
    text = ledger.render()
    for line in ("repair.deposit_paid: 45.00 [payment system]", "repair.deposit_stated: 50.00 [customer]",
                 "billing.disputed_amount: 96.40 [later invoice lookup]", "billing.status: credit pending [later invoice lookup]",
                 "billing.amount_stated: 80.00 [customer]"):
        assert line in text
    assert "118.40" not in text


def test_trimming_claims_of_the_pages():
    assert len(lookup(1)) == 31 and len(trim(lookup(1), CANCEL_FIELDS)) == 7
    raw = [size(lookup(n)) for n in range(1, 7)]
    slim = [size(trim(lookup(n), CANCEL_FIELDS)) for n in range(1, 7)]
    assert sum(raw[:3]) <= ex3_trim.BUDGET < sum(raw[:4])          # crosses the budget at the fourth lookup
    assert 7000 < sum(raw) < 7300 and 1000 < sum(slim) < 1200
    assert max(sum(slim[:n]) for n in range(1, 7)) < ex3_trim.BUDGET
    assert "check_in" not in trim(lookup(1), CANCEL_FIELDS)
    assert "check_in" in trim(lookup(1), CANCEL_FIELDS + ["check_in"])
    cleared = clear_old([trim(lookup(n), CANCEL_FIELDS) for n in range(1, 7)], 2)
    assert cleared[0] == {"cleared": "BK-0001"} and cleared[-1]["id"] == "BK-0006" and len(cleared) == 6


def test_basic_exercise_arithmetic():
    assert (15 * 960, 15 * 6 * 40, 6 * 40 / 960) == (14400, 3600, 0.25)
    assert (14400 // 4, 3600 // 4) == (3600, 900)


def test_position_claims_of_the_pages():
    plain, framed = concatenate(REPORTS), structured(REPORTS)
    assert len(plain) == 2612 and plain.find("stops before the strike") == 1310
    assert "stops before the strike" not in skim(plain) and "stops before the strike" in skim(framed)
    assert framed.splitlines()[1].startswith("- R4")
    assert "stops before the strike" in skim(plain, 1400)           # the note on Example 4 about width
    for r in REPORTS:
        assert f'## {r["id"]} ' in framed


def test_handoff_claims_of_the_pages():
    a, b = STRUCTURED[0], STRUCTURED[1]
    assert compare_without_metadata(a, b).startswith("conflict")
    assert compare(a, b).startswith("differ, but explained")
    assert compare(a, {**b, "data_year": a["data_year"], "method": a["method"]}).startswith("conflict: same year and method")
    assert compare(a, {**a}) == "agree"
    assert compare(a, {**a, "method": "other"}) == "agree"           # self-check 2 of the implementation page
    assert 900 < hsize(VERBOSE) < 1000 and 300 < hsize(STRUCTURED[:2]) < 400
    kept = fit(STRUCTURED, 420)
    assert [k["claim"] for k in kept] == ["average vessel wait", "average vessel wait"]


@pytest.mark.parametrize("module", MODULES)
def test_examples_run_and_are_deterministic(module):
    a = run_main(module)
    assert a and a == run_main(module)


def test_code_is_standard_library_only_and_makes_no_calls():
    import ccar_f.ts_5_1 as pkg
    for f in Path(pkg.__file__).parent.glob("*.py"):
        text = f.read_text(encoding="utf-8")
        for banned in ("import subprocess", "import socket", "urllib", "import requests", "http.client", "os.system", "import random", "anthropic", "open("):
            assert banned not in text, f"{f.name} uses {banned}"
