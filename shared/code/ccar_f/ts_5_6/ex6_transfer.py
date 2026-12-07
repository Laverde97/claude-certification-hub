"""Example 6: the same engine on electricity prices, with different topics and different documents."""
from __future__ import annotations

import sys

from .engine import annotate, blocking, classify, decide, fmt, like_for_like, merge, render_report, series
from .world import TARIFF_LABEL, tariff_outputs


def main(argv: list[str] | None = None) -> None:
    claims = [c for c in merge(tariff_outputs()) if not blocking(c)]
    findings = classify(claims)
    conflict = next(f for f in findings if f.status == "conflict")
    d = decide(conflict, "t02", "the question is about the average price paid, which the regulator reports; the comparison site lists only the cheapest tariff")
    for line in render_report(findings, labels=TARIFF_LABEL, decisions={(conflict.topic, conflict.period): d}):
        print(line)
    rows = series(claims, "unit_price")
    a, b = rows[0], rows[1]
    print(f"\nchange {a.period} -> {b.period}: {b.value - a.value:+.2f} USD/kWh ({(b.value - a.value) / a.value:+.1%}), same method: {like_for_like(a, b)}")
    print(f"{rows[2].cid} ({rows[2].period}, {rows[2].method}) is not part of that change: like for like with {a.cid}? {like_for_like(a, rows[2])}")
    t04, t05 = (next(c for c in claims if c.cid == cid) for cid in ("t04", "t05"))
    print(f"\nnote: {t05.cid} reads {t05.excerpt!r}")
    print(f"it names the operator's own outlook, which is the document of {t04.cid}: the 'agreed' line rests on one origin, not two.")
    print("The engine cannot see that; a reader has to, or the record needs a derived-from mark (Advanced 2 in the practice page).")
    print("No engine code changed: only the claims and the labels did.")


if __name__ == "__main__":
    main(sys.argv[1:])
