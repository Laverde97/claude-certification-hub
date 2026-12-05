"""TS 4.3 executable examples: schema subset, mock tool caller, semantic check and design comparison (teaching model)."""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import pytest
from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_4_3 import ex1_syntax, ex2_choice, ex3_semantic, ex4_design  # noqa: E402
from ccar_f.ts_4_3 import tooluse as tu  # noqa: E402
from ccar_f.ts_4_3.schema import validate  # noqa: E402

MODULES = [ex1_syntax, ex2_choice, ex3_semantic, ex4_design]


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


def test_free_text_loses_four_documents_and_tool_calls_none():
    out = run_main(ex1_syntax)
    assert "8 of 12 parse as JSON" in out and "all 12 schema-valid" in out
    assert "['$.line_items: required']" in out


def test_the_validator_reports_the_path_of_a_nested_error():
    doc = {**tu.INVOICES[0], "line_items": [{"description": "x"}]}
    assert validate(doc, tu.INVOICE_SCHEMA) == ["$.line_items[0].amount: required"]


@pytest.mark.parametrize("choice,calls,text,right", [
    ("auto", 9, 3, 8), ("any", 12, 0, 10), ({"name": "extract_invoice"}, 12, 0, 6),
])
def test_tool_choice_counts(choice, calls, text, right):
    s = tu.summary(tu.run(tu.MIXED, choice))
    assert (s["tool_calls"], s["text"], s["schema_valid"], s["correct"]) == (calls, text, calls, right)


def test_forced_metadata_always_returns_a_metadata_object():
    results = tu.run(tu.MIXED, {"name": "extract_metadata"})
    assert all(r["action"] == "extract_metadata" and not r["schema_errors"] for r in results)


def test_which_documents_auto_and_any_miss():
    auto = tu.run(tu.MIXED, "auto")
    assert [r["doc"] for r in auto if r["payload"] is None] == ["RCP-04", "NOTE-01", "NOTE-02"]
    wrong = [(r["doc"], r["action"]) for r in tu.run(tu.MIXED, "any") if not r["correct"]]
    assert wrong == [("NOTE-01", "extract_invoice"), ("NOTE-02", "extract_receipt")]


def test_three_semantic_errors_pass_the_schema():
    results = tu.run(tu.INVOICES, {"name": "extract_invoice"})
    assert not any(r["schema_errors"] for r in results)
    errors = [e for r in results for e in ex3_semantic.semantic_errors(r["payload"])]
    assert errors == [
        "INV-03: line items sum to 100.00, total says 90.00",
        "INV-08: line items sum to 190.00, total says 180.00",
        "INV-11: due_date '4 May 2026' is not ISO",
    ]


def test_a_value_in_the_wrong_field_passes_the_schema():
    doc = {**tu.MIXED[6], "receipt_id": "shop-1"}
    assert validate(doc, tu.RECEIPT_SCHEMA) == []


def test_required_fields_fabricate_and_nullable_fields_do_not():
    assert ex4_design.count_absent(nullable=False) == (18, 0)
    assert ex4_design.count_absent(nullable=True) == (0, 18)


def test_enum_escape_hatch_and_normalisation():
    outside = [c for c in ex4_design.CATEGORIES if c not in ex4_design.KNOWN]
    assert len(ex4_design.CATEGORIES) == 12 and len(outside) == 3
    assert all(ex4_design.classify(c, False) == ("invoice", None) for c in outside)
    assert all(ex4_design.classify(c, True) == ("other", c) for c in outside)
    assert ex4_design.to_iso("03/04/2026") == "2026-04-03"
    out = run_main(ex4_design)
    assert "3 of 12 already ISO" in out and "12 of 12 normalised" in out


@pytest.mark.parametrize("module", MODULES)
def test_examples_run_and_are_deterministic(module):
    a = run_main(module)
    assert a and a == run_main(module)


def test_code_is_standard_library_only_and_makes_no_calls():
    import ccar_f.ts_4_3 as pkg
    for f in Path(pkg.__file__).parent.glob("*.py"):
        text = f.read_text(encoding="utf-8")
        for banned in ("import subprocess", "import socket", "urllib", "import requests", "http.client", "os.system", "import random", "anthropic", "open("):
            assert banned not in text, f"{f.name} uses {banned}"
