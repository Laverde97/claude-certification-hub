"""Source-level bilingual equivalence between the en/ and es/ trees."""
from __future__ import annotations

import re

import yaml

from conftest import ROOT, source_pages

HEADING_ID = re.compile(r"^#{2,6} .*\{#([\w-]+)[^}]*\}\s*$", re.M)
ANY_HEADING = re.compile(r"^(#{2,6}) (.+)$", re.M)
DATA_COMPONENT = re.compile(r'data-cch="([\w-]+)"')
INCLUDE = re.compile(r"\{\{< include ([^>]+) >\}\}")
LINK = re.compile(r"\]\(([^)#\s]+\.qmd)(#[\w-]+)?\)")


def read(lang, rel):
    return (ROOT / lang / rel).read_text(encoding="utf-8")


def body(text):
    """Page body without front matter or fenced code."""
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    # A heading right after a callout opener is the callout title, not a page section.
    return re.sub(r"(^::: \{\.callout[^\n]*\n)#{2,6} [^\n]*\n", r"\1", text, flags=re.M)


def test_same_page_set():
    assert source_pages("en") == source_pages("es")
    assert len(source_pages("en")) >= 10


def test_every_section_heading_has_an_explicit_id():
    for lang in ("en", "es"):
        for rel in source_pages(lang):
            for level, text in ANY_HEADING.findall(body(read(lang, rel))):
                assert "{#" in text, f"{lang}/{rel}: heading without explicit id: {text}"


def test_anchor_ids_components_includes_and_links_match():
    for rel in source_pages("en"):
        en, es = body(read("en", rel)), body(read("es", rel))
        assert HEADING_ID.findall(en) == HEADING_ID.findall(es), f"{rel}: section ids differ"
        assert DATA_COMPONENT.findall(en) == DATA_COMPONENT.findall(es), f"{rel}: components differ"
        assert INCLUDE.findall(en) == INCLUDE.findall(es), f"{rel}: includes differ"
        assert LINK.findall(en) == LINK.findall(es), f"{rel}: internal links differ"


def test_language_configs_mirror_each_other():
    cfg = {lang: yaml.safe_load(read(lang, "_quarto.yml")) for lang in ("en", "es")}
    assert cfg["en"]["lang"] == "en" and cfg["es"]["lang"] == "es"
    assert cfg["en"]["project"] == cfg["es"]["project"]
    assert cfg["en"]["metadata-files"] == cfg["es"]["metadata-files"]
    nav = {l: [i["href"] for i in cfg[l]["website"]["navbar"]["left"]] for l in cfg}
    assert nav["en"] == nav["es"]
    assert len(nav["en"]) == 9  # Home | Certifications | Study Plan | Domains | Labs | Exam Simulator | Progress | Resources | About
    texts = {l: [i["text"] for i in cfg[l]["website"]["navbar"]["left"]] for l in cfg}
    assert sum(a != b for a, b in zip(texts["en"], texts["es"])) >= 8, "navbar labels must be translated"
    side = {l: [i["href"] for i in cfg[l]["website"]["sidebar"][0]["contents"]] for l in cfg}
    assert side["en"] == side["es"]
    for k in ("search", "bread-crumbs", "page-navigation"):
        assert cfg["en"]["website"][k] == cfg["es"]["website"][k]
    assert cfg["en"]["website"]["site-url"].endswith("/en/") and cfg["es"]["website"]["site-url"].endswith("/es/")


def test_front_matter_keys_match():
    for rel in source_pages("en"):
        fm = {l: yaml.safe_load(re.match(r"\A---\n(.*?)\n---\n", read(l, rel), re.S).group(1)) for l in ("en", "es")}
        assert set(fm["en"]) == set(fm["es"]), rel
        for k in ("page-layout", "toc", "body-classes"):
            assert fm["en"].get(k) == fm["es"].get(k), f"{rel}: {k}"


def test_spanish_pages_are_actually_spanish():
    marker = re.compile(r"\b(el|la|los|las|de|del|para|con|que)\b", re.I)
    for rel in source_pages("es"):
        words = body(read("es", rel)).split()
        hits = sum(1 for w in words if marker.fullmatch(w.strip(".,;:()*")))
        assert hits / max(len(words), 1) > 0.08, f"es/{rel} looks untranslated"


def test_spanish_depth_is_comparable():
    # Detection of truncated translations only — not evidence of quality.
    for rel in source_pages("en"):
        en, es = len(body(read("en", rel)).split()), len(body(read("es", rel)).split())
        assert es >= 0.85 * en, f"{rel}: ES has {es} words vs EN {en}"
