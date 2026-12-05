"""Checks on the rendered _site/ (run scripts/build.py first)."""
from __future__ import annotations

import json
import re
from pathlib import Path
from urllib.parse import unquote, urljoin, urlparse

import pytest
from bs4 import BeautifulSoup

from conftest import ROOT

pytestmark = pytest.mark.site


def html_pages(site: Path, lang: str):
    base = site / lang
    return [p for p in base.rglob("*.html") if not p.relative_to(base).as_posix().startswith(("_shared/", "site_libs/"))]


@pytest.mark.parametrize("lang", ["en", "es"])
def test_html_lang_and_separate_search_index(site, lang):
    pages = html_pages(site, lang)
    assert pages
    for p in pages:
        soup = BeautifulSoup(p.read_text(encoding="utf-8"), "html.parser")
        assert soup.html.get("lang") == lang, p
        assert soup.find("meta", attrs={"name": "quarto:offset"}), p
    index = json.loads((site / lang / "search.json").read_text(encoding="utf-8"))
    hrefs = {e["href"] for e in index}
    assert hrefs and all(not h.startswith(("../", "/")) for h in hrefs), "search index must only reference its own tree"


def test_page_map_matches_both_trees(site):
    pm = json.loads((site / "page-map.json").read_text(encoding="utf-8"))
    assert pm["pages"]["en"] == pm["pages"]["es"]
    for lang in ("en", "es"):
        for rel in pm["pages"][lang]:
            assert (site / lang / rel).exists()


def test_rendered_section_ids_match(site):
    for p in html_pages(site, "en"):
        rel = p.relative_to(site / "en")
        ids = {lang: [s.get("id") for s in BeautifulSoup((site / lang / rel).read_text(encoding="utf-8"), "html.parser").select("main section[id]")] for lang in ("en", "es")}
        assert ids["en"] == ids["es"], rel


def test_internal_links_resolve(site):
    broken = []
    for lang in ("en", "es"):
        for p in html_pages(site, lang):
            soup = BeautifulSoup(p.read_text(encoding="utf-8"), "html.parser")
            for tag, attr in (("a", "href"), ("link", "href"), ("script", "src"), ("img", "src")):
                for el in soup.find_all(tag):
                    url = el.get(attr)
                    if not url or url.startswith(("#", "mailto:", "javascript:", "data:")) or urlparse(url).scheme:
                        continue
                    target = Path(unquote(urljoin(p.as_posix(), url.split("#")[0].split("?")[0])))
                    if target.is_dir():
                        target = target / "index.html"
                    if not target.exists():
                        broken.append(f"{p.relative_to(site)} -> {url}")
    assert not broken, "\n".join(broken)


def test_no_root_absolute_urls(site):
    # GitHub Pages serves under /claude-certification-hub/: root-absolute links would break.
    offenders = []
    for lang in ("en", "es"):
        for p in html_pages(site, lang):
            for m in re.finditer(r'(?:href|src)="(/[^/"][^"]*)"', p.read_text(encoding="utf-8")):
                offenders.append(f"{p.relative_to(site)}: {m.group(1)}")
    assert not offenders, offenders[:10]


def test_shared_assets_published_without_tests(site):
    for lang in ("en", "es"):
        js = site / lang / "_shared" / "js"
        assert (js / "main.js").exists()
        assert not list(js.rglob("*.test.js"))
