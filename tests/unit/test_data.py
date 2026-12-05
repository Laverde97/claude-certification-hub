"""Canonical data: schema validity and fidelity to the official exam guide v1.1."""
from __future__ import annotations

import json
from pathlib import Path

import jsonschema
import pytest

from conftest import ROOT, load_json

SCHEMA_PAIRS = [
    ("schemas/registry.schema.json", "shared/data/certifications/registry.json"),
    ("schemas/blueprint.schema.json", "shared/data/ccar-f/blueprint.json"),
    ("schemas/coverage.schema.json", "shared/data/ccar-f/coverage.json"),
]


@pytest.mark.parametrize("schema,data", SCHEMA_PAIRS)
def test_data_matches_schema(schema, data):
    jsonschema.Draft202012Validator(load_json(schema)).validate(load_json(data))


def test_progress_schema_is_valid_schema():
    jsonschema.Draft202012Validator.check_schema(load_json("schemas/progress.schema.json"))


def test_blueprint_matches_guide(blueprint):
    # Guide v1.1 §3–§6 (pp. 2–24)
    assert blueprint["source"]["version"] == "1.1"
    assert blueprint["exam"]["items"] == 60
    assert blueprint["exam"]["minutes"] == 120
    assert blueprint["exam"]["scenarios_presented"] == 4
    assert blueprint["exam"]["scenario_bank"] == 6
    assert blueprint["exam"]["passing_scaled_score"] == 720
    weights = {d["id"]: d["weight"] for d in blueprint["domains"]}
    assert weights == {"d1": 27, "d2": 18, "d3": 20, "d4": 20, "d5": 15}
    counts = {d["id"]: len(d["task_statements"]) for d in blueprint["domains"]}
    assert counts == {"d1": 7, "d2": 5, "d3": 6, "d4": 6, "d5": 6}
    assert len(blueprint["scenarios"]) == 6
    assert len(blueprint["exercises"]) == 4


def test_canonical_ids_unique_and_consistent(blueprint):
    ts = [t for d in blueprint["domains"] for t in d["task_statements"]]
    ids = [t["id"] for t in ts]
    assert len(ids) == len(set(ids)) == 30
    for d in blueprint["domains"]:
        for t in d["task_statements"]:
            assert t["number"].split(".")[0] == str(d["number"])
            assert t["id"] == f"ts-{t['number']}"
            assert t["title_en"] and t["title_es"] and t["title_en"] != t["title_es"]
    domain_ids = {d["id"] for d in blueprint["domains"]}
    for s in blueprint["scenarios"]:
        assert set(s["primary_domains"]) <= domain_ids


def test_coverage_matrix_tracks_every_task_statement(blueprint):
    cov = load_json("shared/data/ccar-f/coverage.json")
    bp_ids = [t["id"] for d in blueprint["domains"] for t in d["task_statements"]]
    assert [t["id"] for t in cov["task_statements"]] == bp_ids


def test_registry_references_existing_blueprints():
    reg = load_json("shared/data/certifications/registry.json")
    for c in reg["certifications"]:
        assert (ROOT / "shared" / "data" / c["blueprint"]).exists()
        for lang in ("en", "es"):
            assert (ROOT / lang / c["path"] / "index.qmd").exists()


def test_i18n_dictionaries_have_identical_keys_and_are_translated():
    en = load_json("shared/data/i18n/en.json")
    es = load_json("shared/data/i18n/es.json")
    assert set(en) == set(es), set(en) ^ set(es)
    untranslated = [k for k in en if en[k] == es[k] and not en[k].isupper()]
    assert not untranslated, f"untranslated ES strings: {untranslated}"
    for k in en:
        assert sorted(_placeholders(en[k])) == sorted(_placeholders(es[k])), k


def _placeholders(s: str) -> list[str]:
    import re
    return re.findall(r"\{(\w+)\}", s)


def test_i18n_keys_used_in_js_exist():
    import re
    en = load_json("shared/data/i18n/en.json")
    used = set()
    for js in (ROOT / "shared" / "js").rglob("*.js"):
        if js.name.endswith(".test.js"):
            continue
        code = re.sub(r"^\s*//.*$", "", js.read_text(encoding="utf-8"), flags=re.M)
        used |= set(re.findall(r"""\bt\(\s*["']([\w.-]+)["']""", code))
    missing = sorted(k for k in used if k not in en)
    assert not missing, missing


def test_coverage_report_is_current():
    import subprocess
    import sys
    res = subprocess.run([sys.executable, "scripts/coverage_report.py", "--check"], cwd=ROOT, capture_output=True, text=True)
    assert res.returncode == 0, res.stdout
