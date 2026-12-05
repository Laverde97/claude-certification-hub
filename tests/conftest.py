from __future__ import annotations

import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SHARED = ROOT / "shared"
SITE = ROOT / "_site"
LANGS = ("en", "es")


def load_json(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def blueprint():
    return load_json("shared/data/ccar-f/blueprint.json")


@pytest.fixture(scope="session")
def site():
    if not (SITE / "page-map.json").exists():
        pytest.skip("_site/ not built — run `python3 scripts/build.py` first")
    return SITE


def source_pages(lang: str) -> list[str]:
    base = ROOT / lang
    return sorted(
        p.relative_to(base).as_posix()
        for p in base.rglob("*.qmd")
        if not any(part.startswith(("_", ".")) for part in p.relative_to(base).parts)
    )
