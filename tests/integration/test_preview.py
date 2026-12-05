"""Public-preview guarantees on the built site: banner, noindex, reduced data, honest labels."""
from __future__ import annotations

import json
import re
import shutil
import sys

import pytest
from bs4 import BeautifulSoup

from conftest import LANGS, ROOT, SITE, load_json

sys.path.insert(0, str(ROOT / "scripts"))

from build import QUESTION_FIELDS, sanitise  # noqa: E402
from sync_shared import progress_figures  # noqa: E402

pytestmark = pytest.mark.site

BANNER = {
    "en": ("Preview · Work in progress", "agent-reviewed, not human-validated", "Unofficial"),
    "es": ("Vista previa · En construcción", "revisado por agentes, sin validación humana", "No oficial"),
}
# Keys that carry internal review records; none may appear at any depth of a published JSON file.
INTERNAL_KEYS = {"review_log", "metadata_log", "content_hash", "review_status", "reviewer", "reviewer_type",
                 "rubric", "notes", "note", "agent_notes", "validation_status", "implementation_status",
                 "knowledge_skills", "ks_ids", "content_basis", "simulator_eligible", "consulted", "sha256"}
NOT_BUILT = {"en": "not built yet", "es": "aún no"}
FIGURE_PAGES = ["index.html", "about/index.html", "dashboard/index.html", "certifications/ccar-f/index.html",
                *(f"certifications/ccar-f/{p}/index.html"
                  for p in ("domains", "resources", "study-plan", "labs", "exam-simulator"))]


def soup(path):
    return BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")


def keys(value):
    if isinstance(value, dict):
        for k, v in value.items():
            yield k
            yield from keys(v)
    elif isinstance(value, list):
        for v in value:
            yield from keys(v)


def test_every_html_page_has_noindex_and_banner(site):
    pages = list(site.rglob("*.html"))
    assert len(pages) > 100
    for p in pages:
        doc = soup(p)
        robots = doc.head.find("meta", attrs={"name": "robots"})
        assert robots and "noindex" in robots["content"], p
        top = p.relative_to(site).parts[0]
        box = doc.select_one("#quarto-announcement" if top in LANGS else ".preview")
        assert box, p
        for lang in ([top] if top in LANGS else LANGS):
            for phrase in BANNER[lang]:
                assert phrase in box.get_text(), (p, phrase)


def test_crawling_is_not_blocked(site):
    for p in site.rglob("robots.txt"):
        assert "disallow" not in p.read_text(encoding="utf-8").lower(), p


def test_published_json_has_no_internal_records(site):
    files = [p for p in site.rglob("*.json") if "_shared" in p.parts]
    assert files
    for p in files:
        assert not INTERNAL_KEYS & set(keys(json.loads(p.read_text(encoding="utf-8")))), p


def test_published_questions_keep_what_the_browser_needs(site):
    source = load_json("shared/data/ccar-f/questions.json")["questions"]
    for lang in LANGS:
        out = json.loads((site / lang / "_shared/data/ccar-f/questions.json").read_text(encoding="utf-8"))["questions"]
        assert len(out) == len(source)
        for a, b in zip(source, out):
            for k in QUESTION_FIELDS:
                assert a.get(k) == b.get(k) or k == "source_references", (a["question_id"], k)
            assert [r["ref"] for r in a["source_references"]] == [r["ref"] for r in b["source_references"]]


def test_only_needed_shared_files_are_published(site):
    assert (site / ".nojekyll").exists()
    for lang in LANGS:
        shared = site / lang / "_shared"
        for gone in ("code", "includes", "css/theme-light.scss", "css/theme-dark.scss",
                     "data/ccar-f/coverage.json", "js/exam/pool.js"):
            assert not (shared / gone).exists(), gone
        # Every static import and every fetched data file still resolves.
        for js in (shared / "js").rglob("*.js"):
            for rel in re.findall(r'from "(\.[^"]+)"', js.read_text(encoding="utf-8")):
                assert (js.parent / rel).exists(), (js, rel)
        for rel in ("data/certifications/registry.json", "data/ccar-f/blueprint.json", "data/ccar-f/glossary.json",
                    "data/ccar-f/flashcards.json", f"data/i18n/{lang}.json"):
            assert (shared / rel).exists(), rel
        assert len(list((shared / "data/ccar-f/units").glob("*.json"))) == len(list((ROOT / "shared/data/ccar-f/units").glob("*.json")))


def test_sanitise_is_idempotent_and_leaves_sources_alone(tmp_path):
    before = (ROOT / "shared/data/ccar-f/questions.json").read_bytes()
    copy = tmp_path / "_shared"
    shutil.copytree(ROOT / "shared", copy, ignore=shutil.ignore_patterns("*.test.js", "__pycache__"))
    sanitise(copy)
    first = {p.relative_to(copy): p.read_bytes() for p in copy.rglob("*") if p.is_file()}
    sanitise(copy)
    assert first == {p.relative_to(copy): p.read_bytes() for p in copy.rglob("*") if p.is_file()}
    assert (ROOT / "shared/data/ccar-f/questions.json").read_bytes() == before


@pytest.mark.parametrize("lang", LANGS)
def test_unbuilt_features_are_labelled(site, lang):
    base = site / lang
    for page in ("study-plan", "labs", "exam-simulator", "resources"):
        doc = soup(base / f"certifications/ccar-f/{page}/index.html")
        assert NOT_BUILT[lang] in doc.main.get_text().lower(), page
        assert re.search(NOT_BUILT[lang], doc.find("meta", attrs={"name": "description"})["content"], re.I), page
    home = soup(base / "index.html")
    cards = {h["id"]: h for h in home.select("section[id]")}
    for card in ("build", "practice", "certify"):
        assert NOT_BUILT[lang] in cards[card].get_text().lower(), card
    for page in ("index.html", "certifications/ccar-f/index.html", "dashboard/index.html", "about/index.html"):
        assert NOT_BUILT[lang] in soup(base / page).main.get_text().lower(), page
    for page in FIGURE_PAGES:
        assert not re.search(r"\b(Phase|Fase)s? ?\d", soup(base / page).get_text()), page
    footer = soup(base / "about/index.html").select_one("footer").get_text()
    assert ("no license" if lang == "en" else "ninguna licencia") in footer


@pytest.mark.parametrize("lang", LANGS)
def test_progress_figures_match_data(site, blueprint, lang):
    fig = progress_figures(blueprint)
    units = {p.stem for p in (ROOT / "shared/data/ccar-f/units").glob("*.json")}
    assert fig["built"] == len(units) and fig["total"] == 30
    expected = [[str(sum(t["id"] in units for t in d["task_statements"])), str(len(d["task_statements"]))] for d in blueprint["domains"]]
    expected.append([str(len(units)), "30"])
    for page in FIGURE_PAGES:
        box = soup(site / lang / page).select_one(".cch-figures")
        assert box, page
        assert [re.findall(r"\d+", row.select("td")[1].get_text()) for row in box.select("tbody tr")] == expected, page
        assert [int(li.get_text().rsplit(":", 1)[1]) for li in box.select("li")] == [fig[k] for k in ("questions", "eligible", "terms", "cards")], page


def test_no_stylesheet_or_page_loads_third_party_assets():
    """Visitors must not be sent to any outside host just by opening a page."""
    css = re.compile(r"""(?:@import\s*(?:url\()?|url\()\s*["']?(?:https?:)?//""", re.I)
    html = re.compile(r"""<(?:script|img|iframe|source)\b[^>]*\bsrc=["'](?:https?:)?//|<link\b[^>]*rel=["'](?:stylesheet|preconnect|preload)["'][^>]*href=["'](?:https?:)?//""", re.I)
    bad = [str(p.relative_to(SITE)) for p in SITE.rglob("*.css") if css.search(p.read_text(encoding="utf-8", errors="ignore"))]
    bad += [str(p.relative_to(SITE)) for p in SITE.rglob("*.html") if html.search(p.read_text(encoding="utf-8", errors="ignore"))]
    assert bad == []
