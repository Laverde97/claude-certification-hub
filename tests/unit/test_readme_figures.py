"""README figures (EN and ES) must equal the figures computed from the data."""
from __future__ import annotations

import re
from collections import Counter

from conftest import ROOT, load_json

DATA = ROOT / "shared" / "data" / "ccar-f"


def _readme_sections():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    i = text.index("## Español")
    return {"en": text[:i], "es": text[i:]}


def _items(name):
    d = load_json(DATA / name)
    return next(v for v in d.values() if isinstance(v, list))


def _first_int_list(text, pattern):
    m = re.search(pattern, text)
    assert m, pattern
    return [int(x) for x in re.findall(r"\d+", m.group(1))]


def test_readme_counts_match_data():
    qs = _items("questions.json")
    eligible = [q for q in qs if q.get("simulator_eligible")]
    by_scenario = Counter(q["scenario_id"] for q in eligible)
    by_domain = Counter(q["domain_id"] for q in qs)
    units = [u for u in _items("coverage.json") if u.get("implementation_status") == "implemented"]
    built = Counter(u["domain_id"] for u in units)
    expect_scn = [by_scenario[f"sc-{i}"] for i in range(1, 7)]
    expect_dom = [by_domain[f"d{i}"] for i in range(1, 6)]
    for lang, text in _readme_sections().items():
        assert f"**{len(qs)} " in text, f"{lang}: question total {len(qs)}"
        assert f"{len(eligible)} " in text, f"{lang}: eligible total {len(eligible)}"
        assert f"{len(_items('glossary.json'))} " in text, f"{lang}: glossary"
        assert f"{len(_items('flashcards.json'))} " in text, f"{lang}: flashcards"
        assert re.search(rf"\*\*{len(units)} (of|de) 30", text), f"{lang}: units built {len(units)}"
        assert _first_int_list(text, r"By domain: ([\d, and]+) for domains" if lang == "en" else r"Por dominio: ([\d, y]+) en los dominios") == expect_dom, lang
        pat = r"scenarios 1 to 6 are ([\d, and]+);" if lang == "en" else r"escenarios 1 a 6 son ([\d, y]+);"
        assert _first_int_list(text, pat) == expect_scn, f"{lang}: eligible per scenario {expect_scn}"
        low = min(range(6), key=lambda i: expect_scn[i]) + 1
        assert (f"scenario {low} has the fewest" if lang == "en" else f"el escenario {low} es el que menos tiene") in text, f"{lang}: lowest scenario {low}"
        for d in range(1, 6):
            n = built[f"d{d}"]
            assert re.search(rf"\| {d} · .*\| {n} (of|de) \d+ \|", text), f"{lang}: domain {d} units {n}"
