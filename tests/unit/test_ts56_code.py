"""TS 5.6 executable examples: claim records, merging, conflicts, time, the report; and the claims the exercises make about outputs."""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import pytest
from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_5_6 import ex1_attribution, ex2_mappings, ex3_conflicts, ex4_dates, ex5_pipeline, ex6_transfer  # noqa: E402
from ccar_f.ts_5_6.engine import (RULES, annotate, answer_challenge, blocking, classify, close, compress, decide, disagreeing_pairs,  # noqa: E402
                                  excerpt_supports, findings_naming_sources, like_for_like, merge, merge_last_wins, problems,
                                  recompress, render_report, resolve_arbitrary, series)
from ccar_f.ts_5_6.world import Claim, ebike_outputs, tariff_outputs  # noqa: E402

MODULES = [ex1_attribution, ex2_mappings, ex3_conflicts, ex4_dates, ex5_pipeline, ex6_transfer]


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


def usable():
    return [c for c in merge(ebike_outputs()) if not blocking(c)]


def claim(cid, topic, value, period, url, published="2025-01-01", excerpt=None, method="m", kind="statistic", unit="", document=None):
    text = excerpt if excerpt is not None else f"The figure was {value:g}."
    return Claim(cid, topic, kind, value, unit, period, published, document if document is not None else f"Doc {url}", url, text, method)


def test_compression_without_mappings_loses_every_source_and_with_mappings_keeps_them():
    subset = [c for c in usable() if c.topic in ex1_attribution.TOPICS]
    assert len(subset) == 7
    bare = recompress(compress(subset, keep_mappings=False))
    kept = recompress(compress(subset, keep_mappings=True))
    assert len(bare) == len(kept) == 3
    assert all(not s.support for s in bare) and answer_challenge(bare, "commuter_share") == []
    assert sum(len(s.support) for s in kept) == 7 and len(answer_challenge(kept, "commuter_share")) == 3
    out = run_main(ex1_attribution)
    assert "layer 1 0 of 7, layer 2 0 of 3" in out and "layer 2 3 of 3" in out and "0 claims to point at" in out


def test_problems_split_into_blocking_and_missing_dates():
    raw = [c for cs in ebike_outputs().values() for c in cs]
    assert len(raw) == 15
    by = {c.cid: c for c in raw}
    assert blocking(by["c13"]) == ["no excerpt"]
    assert blocking(by["c14"]) == ["excerpt does not contain the value"] and by["c14"].value == 89 and "98" in by["c14"].excerpt
    assert blocking(by["c08"]) == [] and len(problems(by["c08"])) == 2
    assert sorted(c.cid for c in raw if blocking(c)) == ["c13", "c14"]


def test_merge_counts_a_document_once_and_last_wins_loses_sources():
    outputs = ebike_outputs()
    merged = merge(outputs)
    assert len(merged) == 14
    c09 = next(c for c in merged if c.cid == "c09")
    assert c09.found_by == ("infra-agent", "news-agent")
    last = merge_last_wins(outputs)
    assert len(last) == 8 and len(merged) - len(last) == 6
    assert len({c.url for c in merged}) == 10 and len({c.url for c in last}) == 7
    assert next(c for c in last if c.topic == "commuter_share").cid == "c03"
    out = run_main(ex2_mappings)
    assert "15 claims in, 14 out" in out and "14 claims in, 8 out; 6 claims" in out


def test_classification_statuses():
    st = {(f.topic, f.period): f.status for f in classify(usable())}
    assert st[("commuter_share", "2023")] == "conflict" and st[("commuter_share", "2024")] == "single"
    assert st[("battery_fire_incidents", "2024")] == "agreed"
    assert st[("charging_points", "2024")] == "recheck"
    assert st[("subsidy_rate", None)] == "undated"
    assert st[("retail_price_median", "2023")] == st[("retail_price_median", "2024")] == "single"
    assert "insurance_claims" not in {t for t, _ in st}


def test_four_rules_give_three_numbers_and_the_average_is_in_no_document():
    conflict = next(f for f in classify(usable()) if f.status == "conflict")
    results = {r: resolve_arbitrary(conflict, r) for r in RULES}
    assert results == {"first listed": 12.0, "highest": 17.5, "average": 14.75, "newest published": 17.5}
    assert len(set(results.values())) == 3 and 14.75 not in {c.value for c in conflict.claims}
    assert all("12.0 %" in " ".join(annotate(conflict)) and "17.5 %" in " ".join(annotate(conflict)) for _ in [0])


def test_decide_needs_a_basis_a_member_claim_and_a_conflict():
    findings = classify(usable())
    conflict = next(f for f in findings if f.status == "conflict")
    d = decide(conflict, "c01", "main mode")
    assert [c.cid for c in d.alternatives] == ["c03"]
    with pytest.raises(ValueError):
        decide(conflict, "c01", "  ")
    with pytest.raises(ValueError):
        decide(conflict, "c09", "reason")
    with pytest.raises(ValueError):
        decide(next(f for f in findings if f.status == "recheck"), "c10", "newest")
    out = run_main(ex3_conflicts)
    assert "rule 'average': the report says 14.75 %" in out and "refused (no basis)" in out


def test_date_blind_comparison_reports_three_false_contradictions():
    claims = usable()
    assert len(disagreeing_pairs(claims, date_aware=False)) == 4
    assert len(disagreeing_pairs(claims, date_aware=True)) == 1
    s = series(claims, "commuter_share")
    assert [c.cid for c in s] == ["c01", "c03", "c02"]
    assert like_for_like(s[0], s[2]) and not like_for_like(s[1], s[2])
    assert round((15.0 - 12.0) / 12.0, 3) == 0.25 and round((1850 - 1720) / 1720, 3) == 0.076
    assert [c.cid for c in sorted(s, key=lambda c: c.published)] == ["c01", "c03", "c02"]
    out = run_main(ex4_dates)
    assert "date-blind: 4 contradictions reported; date-aware: 1. 3 were time differences" in out
    assert "change of +3 points (+25.0% relative)" in out and "(+7.6% relative)" in out and "not comparable" in out


def test_pipeline_report_sections_and_checks():
    outputs = ebike_outputs()
    findings = classify([c for c in merge(outputs) if not blocking(c)])
    conflict = next(f for f in findings if f.status == "conflict")
    report = render_report(findings, decisions={(conflict.topic, conflict.period): decide(conflict, "c01", "survey definition")})
    text = "\n".join(report)
    for heading in ("## Well established", "## Contested", "## One source only", "## Needs a recheck", "## Cannot be placed in time"):
        assert heading in text
    assert "coordinator's reading for this question: 12.0 %" in text and "item " in text and "reports:" in text and "  * " in text
    assert findings_naming_sources(report, findings) == (9, 9)
    out = run_main(ex5_pipeline)
    assert "naive 0 of 8 lines, structured 9 of 9" in out and "no usable source for 'E-bike theft insurance claims': 2 claims" in out
    assert "lines that name a source: 0 of 8" in out


def test_transfer_runs_on_other_claims_and_the_engine_is_unchanged():
    claims = [c for c in merge(tariff_outputs()) if not blocking(c)]
    st = {(f.topic, f.period): f.status for f in classify(claims)}
    assert st[("unit_price", "2026-Q1")] == "conflict" and st[("peak_demand", "2025")] == "agreed"
    s = series(claims, "unit_price")
    assert like_for_like(s[0], s[1]) and not like_for_like(s[0], s[2])
    out = run_main(ex6_transfer)
    assert "+0.03 USD/kWh (+14.3%)" in out and "No engine code changed" in out


def test_exercise_basic_1_records():
    r1 = claim("r1", "pick_errors", 18, None, "u1", None, "Picking errors fell by 18 % during the pilot.", document="Warehouse Robotics Pilot Report")
    r2 = claim("r2", "delivery", 4.2, None, "u2", "2024-01", "Average delivery time was 4.2 days in the 2022 trial.", document="")
    r3 = claim("r3", "adoption", 31, "2024", "", "2025-02", "nearly a third of sites adopted the system", document="Industry Weekly")
    assert blocking(r1) == [] and len(problems(r1)) == 2
    assert blocking(r2) == ["no document name"]
    assert blocking(r3) == ["no URL", "excerpt does not contain the value"]


def test_exercise_intermediate_1_statuses_and_pairs():
    cs = [claim("A", "vac", 6.1, "2024-Q4", "P"), claim("B", "vac", 6.3, "2024-Q4", "Q"), claim("C", "vac", 7.4, "2025-Q1", "R"),
          claim("F", "vac", 4.7, "2025-Q1", "R"), claim("D", "rent", 118, "2025-Q1", "S"), claim("E", "rent", 131, "2025-Q1", "T")]
    st = {(f.topic, f.period): f.status for f in classify(cs)}
    assert st == {("vac", "2024-Q4"): "agreed", ("vac", "2025-Q1"): "recheck", ("rent", "2025-Q1"): "conflict"}
    assert len(disagreeing_pairs(cs, False)) == 5 and len(disagreeing_pairs(cs, True)) == 1
    assert close(6.1, 6.3) and round(abs(6.1 - 6.3) / 6.3, 3) == 0.032 and round(13 / 131, 3) == 0.099


def test_exercise_intermediate_2_average_is_in_no_document():
    cs = [claim("D", "rent", 118, "2025-Q1", "S"), claim("E", "rent", 131, "2025-Q1", "T")]
    f = classify(cs)[0]
    assert f.status == "conflict" and resolve_arbitrary(f, "average") == 124.5 and decide(f, "E", "signed leases").chosen == "E"


def test_exercise_intermediate_3_renders_each_kind_in_its_form():
    rev = [claim(f"q{i}", "revenue", v, f"2025-Q{i}", f"f{i}", f"2025-0{i}-15", kind="financial", unit="USD") for i, v in ((1, 10), (2, 12), (3, 11), (4, 13))]
    news = claim("n1", "rule", None, "2026", "n", kind="news", excerpt="The regulator will require the connector standard from next year, with a delay for small suppliers.")
    tech = [claim("t1", "limit_rate", 60, "2026", "t", kind="technical", unit="per minute"), claim("t2", "limit_size", 5, "2026", "t2", kind="technical", unit="MB")]
    from ccar_f.ts_5_6.engine import classify as cl
    labels = {"revenue": "Revenue", "rule": "Connector rule", "limit_rate": "Rate limit", "limit_size": "Payload limit"}
    text = "\n".join(render_report(cl(rev + [news] + tech), labels=labels))
    assert "item " in text and text.count("Revenue ") >= 4 and "reports: The regulator will require" in text and "  * Rate limit" in text and "  * Payload limit" in text


def test_exercise_advanced_2_documents_agree_but_origins_do_not():
    cs = [claim("d1", "unemp", 31, "2025", "agency"), claim("d2", "unemp", 31, "2025", "paper"), claim("d3", "unemp", 31, "2025", "blog"), claim("d4", "unemp", 36, "2025", "uni")]
    f = classify(cs)[0]
    assert f.status == "conflict" and round(abs(31 - 36) / 36, 3) == 0.139
    assert len({c.url for c in f.claims if c.value == 31}) == 3   # three documents; the engine cannot see that two repeat the first


def test_excerpt_check_is_a_text_test():
    assert excerpt_supports(claim("x", "t", 98, "2024", "u", excerpt="claims numbered 98 in 2024")) and not excerpt_supports(claim("x", "t", 89, "2024", "u", excerpt="claims numbered 98 in 2024"))
    assert excerpt_supports(claim("x", "t", 1850, "2024", "u", excerpt="was USD 1,850 in 2024"))
    assert not excerpt_supports(claim("x", "t", 12, "2024", "u", excerpt="in 2012.5 units"))   # no partial match inside another number


@pytest.mark.parametrize("module", MODULES)
def test_examples_run_and_are_deterministic(module):
    a = run_main(module)
    assert a and a == run_main(module)


def test_code_is_standard_library_only_and_makes_no_calls():
    import ccar_f.ts_5_6 as pkg
    for f in Path(pkg.__file__).parent.glob("*.py"):
        text = f.read_text(encoding="utf-8")
        for banned in ("import subprocess", "import socket", "urllib", "import requests", "http.client", "os.system", "import random", "anthropic", "open(", "import time", "sleep("):
            assert banned not in text, f"{f.name} uses {banned}"
