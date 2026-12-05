"""The partial-render guard in build.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

from build import missing_assets  # noqa: E402

HTML = '<link href="_shared/css/site.css" rel="stylesheet"><script src="site_libs/a.js"></script>'


def _page(tmp_path: Path, html: str) -> Path:
    for rel in ("_shared/css/site.css", "site_libs/a.js"):
        target = tmp_path / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("x", encoding="utf-8")
    page = tmp_path / "page.html"
    page.write_text(html, encoding="utf-8")
    return page


def test_complete_page_passes(tmp_path):
    assert missing_assets(_page(tmp_path, HTML)) == []


def test_missing_stylesheet_is_reported(tmp_path):
    page = _page(tmp_path, HTML + '<link href="site_libs/gone.css" rel="stylesheet">')
    assert missing_assets(page) == ["site_libs/gone.css"]


def test_page_without_shared_assets_is_reported(tmp_path):
    assert missing_assets(_page(tmp_path, '<script src="site_libs/a.js"></script>'))
