"""Example 1: an accuracy figure that hides a weak segment, and a gate that looks at every segment."""
from __future__ import annotations

import math
import sys

from .engine import FIXED, MIN_N, TARGET, above, accuracy, by_segment, by_type, gate, tally
from .world import generate, tenancy_world


def main(argv: list[str] | None = None) -> None:
    world = tenancy_world()
    valid = generate(world, 3000, 0, 11)
    errors = sum(not r.correct for r in valid)
    print(f"== A. one number: {len(valid)} labelled records, accuracy {accuracy(valid):.1%}, {errors} wrong")
    print(f"  {'document type':<20} {'records':>7} {'share':>6} {'accuracy':>9}")
    for k, (n, ok) in tally(valid, by_type).items():
        print(f"  {k:<20} {n:>7} {n / len(valid):>6.1%} {ok / n:>9.1%}")
    print(f"  {'segment (type, field)':<42} {'records':>7} {'share':>6} {'accuracy':>9} {'share of errors':>16}")
    for k, (n, ok) in tally(valid, by_segment).items():
        print(f"  {k[0] + ' / ' + k[1]:<42} {n:>7} {n / len(valid):>6.1%} {ok / n:>9.1%} {(n - ok) / errors:>16.1%}")

    prod = generate(world, 1500, 1, 101)
    print(f"\n== B. anti-pattern: the aggregate decides. Rule: overall {accuracy(valid):.1%} >= 95%, so accept every record with confidence >= {FIXED}")
    auto = above(prod, FIXED)
    bad = [r for r in auto if not r.correct]
    print(f"  week 1: {len(auto)} of {len(prod)} accepted without review; {len(bad)} of them wrong ({len(bad) / len(auto):.1%})")
    seg_bad = tally(auto, by_segment)
    worst = max(seg_bad.items(), key=lambda kv: kv[1][0] - kv[1][1])
    w_n, w_ok = worst[1]
    print(f"  worst segment: {worst[0][0]} / {worst[0][1]}: {w_n - w_ok} wrong of {w_n} accepted ({(w_n - w_ok) / w_n:.1%}), "
          f"{(w_n - w_ok) / len(bad):.1%} of all accepted errors")

    print(f"\n== C. correction: a gate per segment (confidence >= {FIXED}, target {TARGET:.0%} at the lower end of the 95% interval, at least {MIN_N} labels)")
    verdicts = gate(valid, FIXED, TARGET, MIN_N)
    print(f"  {'segment':<42} {'labels':>6} {'observed':>9} {'lower end':>10}  verdict")
    for k, (v, n, p, lo) in verdicts.items():
        print(f"  {k[0] + ' / ' + k[1]:<42} {n:>6} {p:>9.1%} {lo:>10.1%}  {v}")
    open_segments = {k for k, v in verdicts.items() if v[0] == "automate"}
    auto2 = [r for r in above(prod, FIXED) if r.segment in open_segments and not r.conflict]
    bad2 = [r for r in auto2 if not r.correct]
    print(f"  week 1 with the gate: {len(auto2)} accepted ({len(auto2) / len(prod):.1%}), {len(bad2)} wrong ({len(bad2) / len(auto2):.1%}); {len(prod) - len(auto2)} go to a person")
    for k, (v, n, p, lo) in verdicts.items():
        if v == "need labels" and n < MIN_N:
            frac = n / len(valid)
            print(f"  {k[1]}: {n} confident labels in {len(valid)}; reaching {MIN_N} would take about {math.ceil(MIN_N / frac)} labelled records (more for the interval to clear the target)")


if __name__ == "__main__":
    main(sys.argv[1:])
