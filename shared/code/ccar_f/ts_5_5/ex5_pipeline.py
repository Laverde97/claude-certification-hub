"""Example 5: four weeks of a review pipeline. A new template appears in week 3; sampling is what notices."""
from __future__ import annotations

import sys
from collections import Counter

from .engine import MIN_N, TARGET, above, by_segment, calibrate, error_estimate, route, stratified_sample
from .world import Rng, generate, tenancy_world

TOLERANCE = 0.03   # error rate the auto-accepted records must stay under (invented policy)
SAMPLE, FLOOR = 90, 10


def main(argv: list[str] | None = None) -> None:
    valid = generate(tenancy_world(), 3000, 0, 11)          # labelled before the new template existed
    world = tenancy_world(drift=True)
    base = calibrate(valid, TARGET, MIN_N)
    print(f"cut-offs from {len(valid)} labelled records; stream: 1500 records a week; from week 3 half of the lease records use a new template (v2)")
    for with_sampling in (False, True):
        thresholds = dict(base)
        print(f"\n== {'with' if with_sampling else 'without'} a weekly stratified sample of {SAMPLE} auto-accepted records (floor {FLOOR} per segment)")
        print(f"  {'week':<5} {'auto':>5} {'read by a person':>17} {'wrong in auto':>14} {'sample errors':>14}  alert")
        for week in range(1, 5):
            rows = generate(world, 1500, week, 100 + week)
            auto = [r for r in rows if route(r, thresholds) == "auto"]
            wrong_auto = sum(not r.correct for r in auto)
            sample_errors, alerts = 0, []
            if with_sampling:
                sample = stratified_sample(auto, by_segment, SAMPLE, FLOOR, Rng(500 + week))
                sample_errors = sum(not r.correct for r in sample)
                for seg, (_, n, errs, lo, hi) in error_estimate(sample, auto, by_segment).items():
                    if lo > TOLERANCE:
                        alerts.append(f"{seg[1]} ({errs} of {n} wrong, lower end {lo:.1%})")
                        thresholds[seg] = None      # back to full review until it is re-labelled and recalibrated
                if alerts:
                    pattern = Counter(r.template for r in sample if not r.correct)
                    alerts.append("errors by template: " + ", ".join(f"{k} {v}" for k, v in sorted(pattern.items())))
            print(f"  {week:<5} {len(auto):>5} {len(rows) - len(auto):>17} {wrong_auto:>14} {sample_errors:>14}  {'; '.join(alerts) if alerts else '-'}")

    print("\n== how often does the alert rule fire on a healthy stream? (no new template, 40 different weeks)")
    healthy, weeks_with_alert, alerts_total = tenancy_world(), 0, 0
    for k in range(40):
        rows = generate(healthy, 1500, 1, 700 + k)
        auto = [r for r in rows if route(r, base) == "auto"]
        sample = stratified_sample(auto, by_segment, SAMPLE, FLOOR, Rng(900 + k))
        fired = [seg for seg, (_, n, errs, lo, hi) in error_estimate(sample, auto, by_segment).items() if lo > TOLERANCE]
        weeks_with_alert += bool(fired)
        alerts_total += len(fired)
    print(f"  {alerts_total} alerts in {weeks_with_alert} of 40 healthy weeks; each one sends a segment back to full review until it is checked")


if __name__ == "__main__":
    main(sys.argv[1:])
