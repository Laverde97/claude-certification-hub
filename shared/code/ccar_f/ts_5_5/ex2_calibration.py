"""Example 2: stated confidence against what was observed, a single cut-off against one per segment, and a held-out check."""
from __future__ import annotations

import sys

from .engine import MIN_N, TARGET, above, accuracy, by_segment, calibrate, choose_threshold, reliability, wilson
from .world import generate, tenancy_world


def accepted_line(label: str, records, rule) -> str:
    kept = [r for r in records if rule(r)]
    bad = sum(not r.correct for r in kept)
    return f"  {label:<46} accepted {len(kept):>4} ({len(kept) / len(records):>5.1%}), wrong {bad:>2} ({bad / len(kept):.1%})"


def main(argv: list[str] | None = None) -> None:
    world = tenancy_world()
    valid = generate(world, 3000, 0, 11)
    print("== A. stated confidence against observed accuracy, all labelled records")
    print(f"  {'band':<10} {'records':>7} {'mean stated':>12} {'observed':>9}")
    for band, n, stated, obs in reliability(valid):
        print(f"  {band:<10} {n:>7} {stated:>12.2f} {obs:>9.2f}")

    print("\n== B. the same table for one segment: handwritten_receipt / paid_on")
    seg = [r for r in valid if r.segment == ("handwritten_receipt", "paid_on")]
    print(f"  {'band':<10} {'records':>7} {'mean stated':>12} {'observed':>9}")
    for band, n, stated, obs in reliability(seg, edges=(0.5, 0.9, 1.0)):
        print(f"  {band:<10} {n:>7} {stated:>12.2f} {obs:>9.2f}")

    prod = generate(world, 3000, 1, 101) + generate(world, 3000, 2, 102)
    print(f"\n== C. one cut-off for everything, or one per segment (checked on {len(prod)} fresh records)")
    clean = [r for r in valid if not r.conflict]
    single = next(t for t in (round(0.5 + 0.01 * i, 2) for i in range(50))
                  if wilson(sum(r.correct for r in above(clean, t)), len(above(clean, t)))[0] >= TARGET)
    print(f"  smallest single cut-off whose accepted records reach {TARGET:.0%} on the whole labelled set: {single}")
    thresholds = calibrate(valid, TARGET, MIN_N)
    for k, t in thresholds.items():
        print(f"    {k[0] + ' / ' + k[1]:<42} cut-off {'never accept' if t is None else t}")
    no_conflict = lambda r: not r.conflict
    print(accepted_line(f"single cut-off {single}", prod, lambda r: r.conf >= single and no_conflict(r)))
    print(accepted_line("per-segment cut-offs", prod, lambda r: thresholds[r.segment] is not None and r.conf >= thresholds[r.segment] and no_conflict(r)))
    weak = [r for r in prod if r.segment == ("handwritten_receipt", "paid_on") and r.conf >= single and no_conflict(r)]
    print(f"  under the single cut-off, paid_on alone: {len(weak)} accepted, {sum(not r.correct for r in weak)} wrong")

    print("\n== D. how many labels the calibration used (cut-offs chosen on a subset, checked on fresh records)")
    for n_labels, interval in ((200, False), (3000, False), (3000, True)):
        subset = valid[:n_labels]
        th = calibrate(subset, TARGET, 10, use_interval=interval)
        usable = sum(t is not None for t in th.values())
        line = accepted_line(f"{n_labels} labels, {'interval' if interval else 'observed accuracy'}", prod,
                             lambda r: th.get(r.segment) is not None and r.conf >= th[r.segment] and no_conflict(r))
        print(line + f"; segments opened {usable}")
    loose = calibrate(valid, TARGET, 10, use_interval=False)
    strict = calibrate(valid, TARGET, 10, use_interval=True)
    for seg_key in loose:
        if loose[seg_key] is not None and strict[seg_key] is None:
            sub = [r for r in prod if r.segment == seg_key and not r.conflict and r.conf >= loose[seg_key]]
            print(f"  opened by the observed-accuracy rule only: {seg_key[0]} / {seg_key[1]} (cut-off {loose[seg_key]}): "
                  f"{len(sub)} accepted on fresh data, {sum(not r.correct for r in sub)} wrong ({1 - accuracy(sub):.1%})")


if __name__ == "__main__":
    main(sys.argv[1:])
