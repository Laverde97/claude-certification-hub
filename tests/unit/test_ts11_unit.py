"""TS 1.1 learning unit: data validity, curriculum traceability and bilingual completeness."""
from __future__ import annotations

import json
import re
import subprocess
import sys

import jsonschema
import pytest
from bs4 import BeautifulSoup

from conftest import ROOT, load_json

UNIT = load_json("shared/data/ccar-f/units/ts-1.1.json")
PAGES = {"index": "index.qmd", **{s["id"]: s["page"].replace(".html", ".qmd") for s in UNIT["sections"]}}
HEADING_ID = re.compile(r"^#{2,6} .*\{#([\w-]+)[^}]*\}\s*$", re.M)


def page_ids(lang: str, page: str) -> set[str]:
    return set(HEADING_ID.findall((ROOT / lang / UNIT["path"] / page).read_text(encoding="utf-8")))


@pytest.mark.parametrize("schema,data", [
    ("unit", "units/ts-1.1.json"), ("question", "questions.json"),
    ("glossary", "glossary.json"), ("flashcards", "flashcards.json"),
])
def test_unit_data_matches_schema(schema, data):
    jsonschema.Draft202012Validator(load_json(f"schemas/{schema}.schema.json")).validate(load_json(f"shared/data/ccar-f/{data}"))


def test_question_bank_passes_structural_validation():
    res = subprocess.run([sys.executable, "scripts/validate_questions.py"], cwd=ROOT, capture_output=True, text=True)
    assert res.returncode == 0, res.stdout
    assert "0 errors · 0 warnings" in res.stdout


def test_question_source_and_json_are_in_sync():
    """The authoring source regenerates exactly the committed JSON (review fields preserved)."""
    before = (ROOT / "shared/data/ccar-f/questions.json").read_text(encoding="utf-8")
    subprocess.run([sys.executable, "scripts/question_sources/ts_1_1.py"], cwd=ROOT, check=True, capture_output=True)
    assert (ROOT / "shared/data/ccar-f/questions.json").read_text(encoding="utf-8") == before


def test_unit_pages_exist_in_both_languages_with_the_same_ids():
    for page in PAGES.values():
        assert page_ids("en", page) == page_ids("es", page), page
        assert page_ids("en", page), page


def test_every_knowledge_and_skill_item_is_taught_practised_and_assessed():
    questions = load_json("shared/data/ccar-f/questions.json")["questions"]
    practice_ids = page_ids("en", PAGES["practice"])
    for ks in UNIT["knowledge_skills"]:
        for ref in ks["sections"]:
            section, anchor = ref.split("#")
            for lang in ("en", "es"):
                assert anchor in page_ids(lang, PAGES[section]), f"{ks['id']}: {lang} {ref} missing"
        assert ks["examples"], ks["id"]
        for ex in ks["examples"]:
            assert list((ROOT / "shared/code/ccar_f/ts_1_1").glob(f"{ex}_*.py")), ex
        assert ks["exercises"] and all(e in practice_ids for e in ks["exercises"]), ks["id"]
        assert any(ks["id"] in q["ks_ids"] for q in questions if "ts-1.1" in q["task_statement_ids"]), ks["id"]


def test_traceability_table_lists_every_item_and_question():
    for lang in ("en", "es"):
        text = (ROOT / lang / UNIT["path"] / "index.qmd").read_text(encoding="utf-8")
        rows = {m.group(1): m.group(2) for m in re.finditer(r"^\| ([KS]\d) \|(.*)$", text, re.M)}
        assert sorted(rows) == sorted(k["id"].upper() for k in UNIT["knowledge_skills"]), lang
        listed = {int(n) for row in rows.values() for n in re.findall(r"\b(\d{1,2})\b", row.split("|")[-2])}
        n = sum(1 for q in load_json("shared/data/ccar-f/questions.json")["questions"] if "ts-1.1" in q["task_statement_ids"])
        assert listed == set(range(1, n + 1)), f"{lang}: questions column must cover all {n} questions"


def test_glossary_anchors_resolve():
    """Every glossary term links to a section that exists in its unit, in both languages."""
    for term in load_json("shared/data/ccar-f/glossary.json")["terms"]:
        unit = load_json(f"shared/data/ccar-f/units/{term['ts_ids'][0]}.json")
        page, anchor = term["unit_anchor"].split("#")
        for lang in ("en", "es"):
            text = (ROOT / lang / unit["path"] / page.replace(".html", ".qmd")).read_text(encoding="utf-8")
            assert anchor in HEADING_ID.findall(text), (term["id"], lang)
    fc = load_json("shared/data/ccar-f/flashcards.json")["cards"]
    terms = {t["id"] for t in load_json("shared/data/ccar-f/glossary.json")["terms"]}
    assert {c["term_id"] for c in fc if "term_id" in c} == terms
    scenario_cards = [c for c in fc if "term_id" not in c]
    assert len([c for c in scenario_cards if "ts-1.1" in c["ts_ids"]]) >= 3, "scenario cards train judgement, not only recall"
    for c in scenario_cards:
        assert c["front_en"] != c["front_es"] and c["back_en"] != c["back_es"]


def test_objectives_are_measurable_and_translated():
    verbs = ("trace", "implement", "decide", "recognise", "design", "diagnose")
    for obj, verb in zip(UNIT["objectives"], verbs):
        assert obj["en"].lower().startswith(verb), obj["id"]
        assert obj["en"] != obj["es"]


# --- Rendered output -----------------------------------------------------------------------
@pytest.mark.site
def test_rendered_unit_has_diagrams_code_and_real_outputs(site):
    base = UNIT["path"]
    for page in PAGES.values():
        html = {lang: (site / lang / base / page.replace(".qmd", ".html")).read_text(encoding="utf-8") for lang in ("en", "es")}
        counts = {lang: len(BeautifulSoup(h, "html.parser").select("pre.mermaid, .mermaid, .cell-output-display .mermaid-js")) for lang, h in html.items()}
        assert counts["en"] == counts["es"], page
    impl = (site / "en" / base / "03-implementation.html").read_text(encoding="utf-8")
    assert "[OK ] D correct" in impl and "status=needs_human" in impl
    mech = BeautifulSoup((site / "es" / base / "02-loop-mechanics.html").read_text(encoding="utf-8"), "html.parser")
    assert len(mech.select("pre.mermaid")) >= 2
    for lang in ("en", "es"):
        soup = BeautifulSoup((site / lang / base / "03-implementation.html").read_text(encoding="utf-8"), "html.parser")
        names = {d.get_text(strip=True) for d in soup.select(".code-with-filename-file pre, .code-with-filename-file")}
        assert any("ex5_antipatterns.py" in n for n in names), lang


def test_scope_metadata_and_simulator_eligibility():
    """Complementary questions are never eligible for the official-format simulator, and every
    scope classification is logged with a passed automated eligibility check."""
    qs = load_json("shared/data/ccar-f/questions.json")["questions"]
    for q in qs:
        assert q["scope"] in ("exam-core", "complementary")
        assert q["simulator_eligible"] == (q["scope"] == "exam-core"), q["question_id"]
        assert q["metadata_log"] and q["metadata_log"][-1]["checks"]["automated"] == "pass", q["question_id"]
        if q["content_basis"] == "docs":
            assert q["scope"] == "complementary", q["question_id"]
    by_id = {q["question_id"]: q for q in qs}
    assert by_id["q-0010"]["scope"] == "complementary" and not by_id["q-0010"]["simulator_eligible"]


def test_scope_metadata_is_outside_the_content_hash():
    sys.path.insert(0, str(ROOT / "scripts" / "question_sources"))
    import ts_1_1  # noqa: E402
    q = dict(load_json("shared/data/ccar-f/questions.json")["questions"][0])
    h = ts_1_1.new_hash(q)
    q["scope"], q["simulator_eligible"] = "complementary", False
    assert ts_1_1.new_hash(q) == h


def test_exercises_and_competence_are_tracked_on_the_page():
    for lang in ("en", "es"):
        text = (ROOT / lang / UNIT["path"] / "05-practice.qmd").read_text(encoding="utf-8")
        for ex in UNIT["exercises"]:
            assert f'data-exercise="{ex["id"]}"' in text, (lang, ex["id"])
            assert ex["id"] in page_ids(lang, "05-practice.qmd")
        assert 'data-cch="competence"' in text


def test_included_outputs_are_real_runs_without_a_built_site():
    """The 'expected output' fragments are regenerated from actual runs and must match a fresh run."""
    import subprocess as sp
    sp.run([sys.executable, "scripts/sync_shared.py", "en"], cwd=ROOT, check=True, capture_output=True)
    for mod in ("ex1_basic_loop", "ex2_multi_tool", "ex3_error_handling", "ex4_production_loop", "ex5_antipatterns"):
        frag = (ROOT / "en" / "_generated" / "outputs" / "ccar_f" / "ts_1_1" / f"{mod}.md").read_text(encoding="utf-8")
        fresh = sp.run([sys.executable, "-m", f"ccar_f.ts_1_1.{mod}"], cwd=ROOT / "shared" / "code",
                       capture_output=True, text=True, check=True, env={"PYTHONDONTWRITEBYTECODE": "1", "PATH": "/usr/bin:/bin"}).stdout
        assert fresh.strip() in frag, mod
