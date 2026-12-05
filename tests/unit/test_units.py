"""Generic checks applied to EVERY authored learning unit (shared/data/ccar-f/units/*.json)."""
from __future__ import annotations

import json
import re

import jsonschema
import pytest

from conftest import ROOT, load_json

UNITS = sorted((ROOT / "shared/data/ccar-f/units").glob("*.json"))
HEADING_ID = re.compile(r"^#{2,6} .*\{#([\w-]+)[^}]*\}\s*$", re.M)
QUESTIONS = load_json("shared/data/ccar-f/questions.json")["questions"]


def ids(lang, unit, page):
    return set(HEADING_ID.findall((ROOT / lang / unit["path"] / page).read_text(encoding="utf-8")))


@pytest.fixture(params=UNITS, ids=lambda p: p.stem)
def unit(request):
    return json.loads(request.param.read_text(encoding="utf-8"))


def pages(unit):
    return ["index.qmd"] + [s["page"].replace(".html", ".qmd") for s in unit["sections"]]


def test_schema(unit):
    jsonschema.Draft202012Validator(load_json("schemas/unit.schema.json")).validate(unit)


def test_pages_mirror_with_identical_ids(unit):
    for page in pages(unit):
        assert ids("en", unit, page) == ids("es", unit, page), page


def test_every_ks_item_is_taught_practised_and_assessed(unit):
    section_page = {s["id"]: s["page"].replace(".html", ".qmd") for s in unit["sections"]}
    practice = section_page[unit["sections"][-1]["id"]]
    pkg = "ts_" + unit["id"].split("-")[1].replace(".", "_")
    for ks in unit["knowledge_skills"]:
        for ref in ks["sections"]:
            sec, anchor = ref.split("#")
            for lang in ("en", "es"):
                assert anchor in ids(lang, unit, section_page[sec]), (unit["id"], ks["id"], lang, ref)
        for ex in ks["examples"]:
            assert list((ROOT / "shared/code/ccar_f" / pkg).glob(f"{ex}_*.py")), (unit["id"], ex)
        for e in ks["exercises"]:
            assert e in ids("en", unit, practice), (unit["id"], e)
        assert any(ks["id"] in q["ks_ids"] for q in QUESTIONS if q["task_statement_ids"][0] == unit["id"]), (unit["id"], ks["id"])


def test_traceability_table_lists_items_and_questions(unit):
    own = sorted(int(q["question_id"][2:]) for q in QUESTIONS if q["task_statement_ids"][0] == unit["id"])
    for lang in ("en", "es"):
        text = (ROOT / lang / unit["path"] / "index.qmd").read_text(encoding="utf-8")
        rows = {m.group(1): m.group(2) for m in re.finditer(r"^\| ([KS]\d) \|(.*)$", text, re.M)}
        assert sorted(rows) == sorted(k["id"].upper() for k in unit["knowledge_skills"]), (unit["id"], lang)
        listed = {int(n) for row in rows.values() for n in re.findall(r"\b(\d{1,3})\b", row.split("|")[-2])}
        assert listed == set(own), (unit["id"], lang, sorted(set(own) ^ listed))


def test_exercises_and_competence_are_tracked(unit):
    practice = unit["sections"][-1]["page"].replace(".html", ".qmd")
    for lang in ("en", "es"):
        text = (ROOT / lang / unit["path"] / practice).read_text(encoding="utf-8")
        for ex in unit["exercises"]:
            assert f'data-exercise="{ex["id"]}"' in text, (unit["id"], lang, ex["id"])
        assert f'data-cch="competence" data-unit="{unit["id"]}"' in text


def test_sections_have_status_components(unit):
    for s in unit["sections"]:
        for lang in ("en", "es"):
            text = (ROOT / lang / unit["path"] / s["page"].replace(".html", ".qmd")).read_text(encoding="utf-8")
            assert f'data-section="{s["id"]}"' in text, (unit["id"], lang, s["id"])
