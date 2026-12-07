#!/usr/bin/env python3
"""Read-only feasibility analysis of the official-format simulator (not an implementation).

Official requirements (guide): 60 items; 4 of the 6 scenarios drawn at random; approximate
domain weights (27/18/20/20/15) as the share of scored items. Nothing else about the
distribution of items per scenario is stated by the guide.

Design assumptions (project, not official): domain quotas 16/11/12/12/9 (the rounded 60 x weights,
see _docs/ARCHITECTURE.md), and an optional balanced split of 15 items per scenario.

Pool: the official pool (exam-core, simulator_eligible, last classification checked), as
shared/js/exam/pool.js defines it.
No question is created, retagged or reclassified.
"""
from __future__ import annotations

import itertools
import json
import sys
from collections import Counter, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "shared" / "data" / "ccar-f"
DOMAINS = ["d1", "d2", "d3", "d4", "d5"]
WEIGHTS = {"d1": 27, "d2": 18, "d3": 20, "d4": 20, "d5": 15}
QUOTA = {"d1": 16, "d2": 11, "d3": 12, "d4": 12, "d5": 9}  # design assumption, sums to 60
ITEMS = 60
BALANCED = 15  # design assumption only


def load_pool() -> list[dict]:
    qs = json.loads((DATA / "questions.json").read_text(encoding="utf-8"))["questions"]

    def confirmed(q):
        log = q.get("metadata_log") or []
        return bool(log) and log[-1].get("checks", {}).get("automated") == "pass"

    return [q for q in qs if q["scope"] == "exam-core" and q["simulator_eligible"] is True and confirmed(q)]


def max_flow(cap: dict[tuple[str, str], int], s: str, t: str) -> int:
    res = dict(cap)
    adj: dict[str, set[str]] = {}
    for (a, b) in cap:
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
        res.setdefault((b, a), 0)
    flow = 0
    while True:
        prev = {s: None}
        dq = deque([s])
        while dq and t not in prev:
            u = dq.popleft()
            for v in adj.get(u, ()):
                if v not in prev and res.get((u, v), 0) > 0:
                    prev[v] = u
                    dq.append(v)
        if t not in prev:
            return flow
        path, v = [], t
        while prev[v] is not None:
            path.append((prev[v], v))
            v = prev[v]
        b = min(res[e] for e in path)
        for (u, v) in path:
            res[(u, v)] -= b
            res[(v, u)] += b
        flow += b


def best_fill(cells: Counter, combo: tuple[str, ...], per_scenario_cap: int | None) -> int:
    """Largest number of distinct items with domain counts <= QUOTA (and <= per-scenario cap)."""
    cap: dict[tuple[str, str], int] = {}
    for sc in combo:
        cap[("S", sc)] = per_scenario_cap if per_scenario_cap is not None else ITEMS
        for d in DOMAINS:
            n = cells[(sc, d)]
            if n:
                cap[(sc, d)] = n
    for d in DOMAINS:
        cap[(d, "T")] = QUOTA[d]
    return max_flow(cap, "S", "T")


def classify(pool: list[dict]) -> list[dict]:
    cells = Counter((q["scenario_id"], q["domain_id"]) for q in pool)
    scen = sorted({q["scenario_id"] for q in pool} | {f"sc-{i}" for i in range(1, 7)})
    rows = []
    for combo in itertools.combinations(scen, 4):
        avail = sum(cells[(sc, d)] for sc in combo for d in DOMAINS)
        by_dom = {d: sum(cells[(sc, d)] for sc in combo) for d in DOMAINS}
        fill = best_fill(cells, combo, None)
        fill_bal = best_fill(cells, combo, BALANCED)
        if avail < ITEMS:
            status = "infeasible"
        elif fill == ITEMS:
            status = "feasible"
        else:
            status = "feasible-with-domain-deviation"
        rows.append({"combo": combo, "available": avail, "by_domain": by_dom, "exact_quota_fill": fill,
                     "balanced15_fill": fill_bal, "status": status,
                     "balanced15_status": "feasible" if fill_bal == ITEMS else "infeasible",
                     "domain_shortfall": {d: max(0, QUOTA[d] - by_dom[d]) for d in DOMAINS if by_dom[d] < QUOTA[d]}})
    return rows


def select(pool: list[dict], combo: tuple[str, ...]) -> dict:
    """Deterministic selection: as many items as the quotas allow, lowest question ids first.

    Every question has exactly one scenario and one domain, so taking the first `quota` ids of each
    domain inside the four scenarios is optimal. Returns the ids and the shortfall per domain.
    """
    ids: list[str] = []
    short: dict[str, int] = {}
    for d in DOMAINS:
        have = sorted(q["question_id"] for q in pool if q["domain_id"] == d and q["scenario_id"] in combo)
        ids += have[: QUOTA[d]]
        if len(have) < QUOTA[d]:
            short[d] = QUOTA[d] - len(have)
    return {"ids": ids, "shortfall": short}


def summary() -> dict:
    pool = load_pool()
    rows = classify(pool)
    return {"size": len(pool),
            "by_scenario": dict(sorted(Counter(q["scenario_id"] for q in pool).items())),
            "by_domain": dict(sorted(Counter(q["domain_id"] for q in pool).items())),
            "multi_select": sum(q["question_type"] == "multiple" for q in pool),
            "counts": dict(Counter(r["status"] for r in rows)),
            "balanced15_feasible": sum(r["balanced15_status"] == "feasible" for r in rows),
            "rows": rows}


def markdown() -> str:
    p = summary()
    L = [f"## Pool: {p['size']} questions ({p['multi_select']} multiple-response)", "",
         f"By scenario: {p['by_scenario']}  ", f"By domain: {p['by_domain']}  ",
         f"Combinations (15): {p['counts']}; balanced 15 per scenario feasible in {p['balanced15_feasible']} of 15.", "",
         "| Combination | Available | Per domain (d1..d5) | Items placeable within domain quotas | With 15 per scenario | Domain shortfall vs quotas | Status |",
         "|---|---:|---|---:|---:|---|---|"]
    for r in p["rows"]:
        L.append(f"| {', '.join(r['combo'])} | {r['available']} | {'/'.join(str(r['by_domain'][d]) for d in DOMAINS)} | {r['exact_quota_fill']} | {r['balanced15_fill']} | {r['domain_shortfall'] or '-'} | {r['status']} |")
    return "\n".join(L)


if __name__ == "__main__":
    pool = load_pool()
    if "--markdown" in sys.argv:
        print(markdown())
    elif "--selections" in sys.argv:
        for r in classify(pool):
            sel = select(pool, r["combo"])
            print("+".join(r["combo"]), len(sel["ids"]), sel["shortfall"] or "ok", " ".join(sel["ids"]))
    else:
        v = summary()
        print(v["size"], v["by_scenario"], v["by_domain"], v["counts"], "balanced15:", v["balanced15_feasible"])
