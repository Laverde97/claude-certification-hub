"""Example 4: differences that come from time, not from disagreement."""
from __future__ import annotations

import sys

from .engine import blocking, classify, disagreeing_pairs, fmt, like_for_like, merge, series
from .world import ebike_outputs


def main(argv: list[str] | None = None) -> None:
    claims = [c for c in merge(ebike_outputs()) if not blocking(c)]

    print("== A. anti-pattern: compare values without looking at the period they describe")
    blind = disagreeing_pairs(claims, date_aware=False)
    aware = disagreeing_pairs(claims, date_aware=True)
    for a, b in blind:
        real = (a, b) in aware
        print(f"  {a.topic}: {fmt(a)} ({a.period}) against {fmt(b)} ({b.period}) -> {'a real disagreement' if real else 'different periods'}")
    print(f"  date-blind: {len(blind)} contradictions reported; date-aware: {len(aware)}. {len(blind) - len(aware)} were time differences")

    print("\n== B. correction: put the figures in a series, and compare only like with like")
    for topic in ("commuter_share", "retail_price_median"):
        rows = series(claims, topic)
        print(f"  {topic}:")
        for c in rows:
            print(f"    {c.period}  {fmt(c):<9} {c.document} [{c.method}]")
        for i, a in enumerate(rows):
            for b in rows[i + 1:]:
                if a.period == b.period:
                    continue
                if like_for_like(a, b):
                    print(f"    {a.cid} ({a.period}) -> {b.cid} ({b.period}): change of {b.value - a.value:+g}{' points' if a.unit == '%' else ''} ({(b.value - a.value) / a.value:+.1%} relative), same method")
                else:
                    print(f"    {a.cid} ({a.period}) -> {b.cid} ({b.period}): not comparable, the methods differ")

    print("\n== C. publication date is not the period")
    rows = [c for c in claims if c.topic == "commuter_share"]
    by_pub = sorted(rows, key=lambda c: c.published)
    by_period = sorted(rows, key=lambda c: (c.period, c.published))
    print("  by publication date: " + ", ".join(f"{c.cid} ({c.published}, about {c.period})" for c in by_pub))
    print("  by period:           " + ", ".join(f"{c.cid} (about {c.period})" for c in by_period))
    print("  read by publication, the trade body's 2023 figure looks like an update of the survey's; both describe 2023")

    print("\n== D. a claim without a period")
    undated = [f for f in classify(claims) if f.status == "undated"]
    for f in undated:
        c = f.claims[0]
        pause = next(x for x in claims if x.topic == "subsidy_pause")
        print(f"  {f.topic}: {fmt(c)} from '{c.document}'; no period, no publication date")
        print(f"  the paused subsidy (reported {pause.published}) may or may not be this one: the record cannot say, so it is kept apart and not combined with anything")


if __name__ == "__main__":
    main(sys.argv[1:])
