"""A teaching model of human review for extractions. Deterministic, offline, standard library only.

What is simulated, and what is not
- The extractor is not a model. Its confidence values and its mistakes come from the invented streams in world.py.
- The labelled validation set, the review queue and the samples are plain lists. "Labelling" a record means reading
  its `correct` flag; every function that does so says so in its name or its docstring.
- Nothing here shows how well calibrated any real model's self-reported confidence is.
"""
from __future__ import annotations

from collections import defaultdict
from math import sqrt
from typing import Callable, Iterable

from .world import Record, Rng

Key = Callable[[Record], object]
by_type: Key = lambda r: r.doc_type
by_segment: Key = lambda r: r.segment
GRID = [round(0.50 + 0.01 * i, 2) for i in range(50)]   # candidate thresholds 0.50 .. 0.99


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% Wilson interval for a proportion k/n."""
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def tally(records: Iterable[Record], key: Key) -> dict[object, tuple[int, int]]:
    """(n, labelled-correct) per group. Uses the labels, so only call it on labelled records."""
    acc: dict[object, list[int]] = defaultdict(lambda: [0, 0])
    for r in records:
        a = acc[key(r)]
        a[0] += 1
        a[1] += r.correct
    return {k: (v[0], v[1]) for k, v in sorted(acc.items(), key=lambda kv: str(kv[0]))}


def accuracy(records: Iterable[Record]) -> float:
    rs = list(records)
    return sum(r.correct for r in rs) / len(rs) if rs else 0.0


def above(records: Iterable[Record], t: float) -> list[Record]:
    return [r for r in records if r.conf >= t]


def gate(labelled: list[Record], fixed: float, target: float, min_n: int) -> dict[object, tuple[str, int, float, float]]:
    """Decide per segment whether its confident extractions may skip review.

    Looks only at labelled records (sources in agreement) with confidence >= `fixed`. Verdicts:
    'automate' when the lower end of the 95% interval reaches `target`;
    'keep review' when the observed accuracy is itself below `target`;
    'need labels' when the observed accuracy is fine but too few records (below `min_n`, or too wide an interval) back it.
    """
    out = {}
    clean = [r for r in labelled if not r.conflict]   # records whose sources disagree are routed on their own, see route()
    for seg, (n, k) in tally(above(clean, fixed), by_segment).items():
        lo, _ = wilson(k, n)
        verdict = "automate" if (lo >= target and n >= min_n) else "keep review" if k / n < target else "need labels"
        out[seg] = (verdict, n, k / n, lo)
    return out


def choose_threshold(labelled: list[Record], target: float, min_n: int, use_interval: bool = True) -> float | None:
    """Smallest threshold whose accepted records (confidence >= t) number at least min_n and reach the target.

    With use_interval the target must be met by the lower end of the 95% Wilson interval; without it, by the observed accuracy.
    """
    clean = [r for r in labelled if not r.conflict]
    for t in GRID:
        sub = above(clean, t)
        k = sum(r.correct for r in sub)
        score = wilson(k, len(sub))[0] if use_interval else (k / len(sub) if sub else 0.0)
        if len(sub) >= min_n and score >= target:
            return t
    return None


def calibrate(labelled: list[Record], target: float, min_n: int, key: Key = by_segment, use_interval: bool = True) -> dict[object, float | None]:
    groups: dict[object, list[Record]] = defaultdict(list)
    for r in labelled:
        groups[key(r)].append(r)
    return {g: choose_threshold(rs, target, min_n, use_interval) for g, rs in sorted(groups.items(), key=lambda kv: str(kv[0]))}


def reliability(labelled: list[Record], edges: tuple[float, ...] = (0.5, 0.8, 0.9, 0.95, 1.0)) -> list[tuple[str, int, float, float]]:
    """Per confidence band: records, mean stated confidence, observed accuracy."""
    rows = []
    for lo, hi in zip(edges, edges[1:]):
        sub = [r for r in labelled if lo <= r.conf < hi or (hi == edges[-1] and r.conf == hi)]
        if sub:
            rows.append((f"{lo:.2f}-{hi:.2f}", len(sub), sum(r.conf for r in sub) / len(sub), accuracy(sub)))
    return rows


def route(r: Record, thresholds: dict[object, float | None], default: float | None = None, use_conflict: bool = True,
          key: Key = by_segment) -> str:
    """'auto' or the reason for review. A segment with no threshold is always reviewed."""
    if use_conflict and r.conflict:
        return "conflict"
    t = thresholds.get(key(r), default)
    if t is None:
        return "no threshold"
    return "low confidence" if r.conf < t else "auto"


def risk_table(labelled: list[Record]) -> dict[tuple[object, int], float]:
    """Observed error rate per (segment, confidence band), lightly smoothed, from labelled records."""
    cells: dict[tuple[object, int], list[int]] = defaultdict(lambda: [0, 0])
    for r in labelled:
        c = cells[(r.segment, band(r.conf))]
        c[0] += 1
        c[1] += not r.correct
    return {k: (v[1] + 1) / (v[0] + 2) for k, v in cells.items()}


def band(conf: float) -> int:
    return 0 if conf < 0.8 else 1 if conf < 0.9 else 2 if conf < 0.95 else 3


def risk(r: Record, table: dict[tuple[object, int], float], conflict_error: float) -> float:
    base = table.get((r.segment, band(r.conf)), 0.5)
    return max(base, conflict_error) if r.conflict else base


def review_batch(batch: list[Record], routed: list[Record], capacity: int, order: str, table=None, conflict_error: float = 0.45):
    """Who gets reviewed when only `capacity` records can be. order: 'arrival' or 'risk'. Returns (reviewed, waiting)."""
    if order == "risk":
        routed = sorted(routed, key=lambda r: (-risk(r, table, conflict_error), r.rid))
    return routed[:capacity], routed[capacity:]


def split(items: list[Record], parts: int) -> list[list[Record]]:
    size = len(items) // parts
    return [items[i * size:(i + 1) * size] for i in range(parts)]


def uniform_sample(items: list[Record], n: int, rng: Rng) -> list[Record]:
    pool = list(items)
    rng.shuffle(pool)
    return pool[:n]


def stratified_sample(items: list[Record], key: Key, n: int, floor: int, rng: Rng) -> list[Record]:
    """Every stratum gets `floor` records (or all it has); the rest of `n` is shared in proportion to stratum size, rounding down, and any slots left go to the largest strata."""
    strata: dict[object, list[Record]] = defaultdict(list)
    for r in items:
        strata[key(r)].append(r)
    take = {k: min(floor, len(v)) for k, v in strata.items()}
    spare = n - sum(take.values())
    total = sum(len(v) for v in strata.values())
    for k, v in strata.items():
        take[k] = min(len(v), take[k] + max(0, int(spare * len(v) / total)))
    leftover = n - sum(take.values())          # rounding left a few slots: give them to the largest strata first
    for k in sorted(strata, key=lambda k: (-len(strata[k]), str(k))):
        if leftover > 0 and take[k] < len(strata[k]):
            take[k] += 1
            leftover -= 1
    out: list[Record] = []
    for k in sorted(strata, key=str):
        pool = list(strata[k])
        rng.shuffle(pool)
        out.extend(pool[:take[k]])
    return out


def error_estimate(sample: list[Record], population: list[Record], key: Key) -> dict[object, tuple[int, int, int, float, float]]:
    """Per stratum: (stratum size, sampled, errors found, lower, upper) for the error rate. Labels are read from the sample only."""
    sizes = tally(population, key)
    out = {}
    for k, (n, ok) in tally(sample, key).items():
        lo, hi = wilson(n - ok, n)
        out[k] = (sizes[k][0], n, n - ok, lo, hi)
    return out


def overall_error(sample: list[Record], population: list[Record], key: Key) -> float:
    """Population-weighted error rate from a stratified sample (each stratum weighted by its size)."""
    est = error_estimate(sample, population, key)
    total = sum(v[0] for v in est.values())
    return sum(v[0] * v[2] / v[1] for v in est.values()) / total


def evidence_found(source: str, evidence: str) -> bool:
    """Check that the quoted evidence appears in the source text, whitespace-normalised. Plain substring test."""
    norm = lambda s: " ".join(s.split()).lower()
    return bool(evidence.strip()) and norm(evidence) in norm(source)


TARGET = 0.97    # accuracy the auto-accepted records must reach (invented policy)
MIN_N = 100      # labelled records a segment needs before its confident share may be trusted (invented policy)
FIXED = 0.90     # the single confidence cut-off that the "naive" rule uses
