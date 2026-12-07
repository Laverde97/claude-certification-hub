"""The X-29 mapping must only name real task statements and agree with the question data."""
from __future__ import annotations

import importlib.util

from conftest import ROOT, load_json


def _mod():
    spec = importlib.util.spec_from_file_location("x29_report", ROOT / "scripts" / "x29_report.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_mapping_names_real_task_statements():
    bp = load_json(ROOT / "shared" / "data" / "ccar-f" / "blueprint.json")
    ids = {t["id"] for d in bp["domains"] for t in d["task_statements"]}
    m = _mod()
    assert set(m.affected()) <= ids and set(m.PARTIAL) <= ids
    assert not set(m.PARTIAL) & set(m.affected())


def test_report_is_consistent_with_the_bank():
    r = _mod().report()
    assert r["questions_in_affected_units"] == len(r["affected_question_ids"])
    assert r["eligible_in_affected_units"] <= r["questions_in_affected_units"] <= r["questions_total"]
    assert sum(r["eligible_outside_affected_by_scenario"].values()) == r["eligible_total"] - r["eligible_in_affected_units"]
