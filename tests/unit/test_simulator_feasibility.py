"""The feasibility analysis is read-only and must agree with the question data and the stated assumptions."""
from __future__ import annotations

import importlib.util

from conftest import ROOT


def _mod():
    spec = importlib.util.spec_from_file_location("simulator_feasibility", ROOT / "scripts" / "simulator_feasibility.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_assumptions_are_consistent():
    m = _mod()
    assert sum(m.QUOTA.values()) == m.ITEMS == 60
    assert set(m.QUOTA) == set(m.WEIGHTS) == set(m.DOMAINS)


def test_pool_never_contains_complementary_or_ineligible_questions():
    m = _mod()
    assert all(q["scope"] == "exam-core" and q["simulator_eligible"] is True for q in m.load_pool())


def test_fifteen_combinations_and_deterministic_selections():
    m = _mod()
    pool = m.load_pool()
    by_id = {q["question_id"]: q for q in pool}
    rows = m.classify(pool)
    assert len(rows) == 15
    for r in rows:
        assert r["balanced15_fill"] <= r["exact_quota_fill"] <= min(60, r["available"])
        sel = m.select(pool, r["combo"])
        ids = sel["ids"]
        assert ids == m.select(list(reversed(pool)), r["combo"])["ids"]
        assert len(ids) == len(set(ids)) == r["exact_quota_fill"] == 60 - sum(sel["shortfall"].values())
        for i in ids:
            assert by_id[i]["scenario_id"] in r["combo"]
        for d, quota in m.QUOTA.items():
            assert sum(by_id[i]["domain_id"] == d for i in ids) == quota - sel["shortfall"].get(d, 0)


def test_max_flow_small_graph():
    m = _mod()
    assert m.max_flow({("S", "a"): 3, ("a", "T"): 2, ("S", "b"): 1, ("b", "T"): 5}, "S", "T") == 3
