"""Example 3: what goes to a person, in what order, when a team can read only so many items a day."""
from __future__ import annotations

import sys
from collections import Counter

from .engine import MIN_N, TARGET, calibrate, evidence_found, review_batch, risk_table, route, split
from .world import generate, tenancy_world

CAPACITY = 60   # records one reviewer team can check per day (invented)


def day_report(label: str, days, thresholds, table, order: str, use_conflict: bool = True) -> tuple[int, int, int]:
    reviewed_total = caught = 0
    backlog = []
    print(f"  {label}")
    for i, day in enumerate(days, 1):
        pool = backlog + day
        routed = [r for r in pool if route(r, thresholds, use_conflict=use_conflict) != "auto"]
        auto = [r for r in day if route(r, thresholds, use_conflict=use_conflict) == "auto"]
        reviewed, waiting = review_batch(routed, routed, CAPACITY, order, table)
        backlog = waiting
        caught += sum(not r.correct for r in reviewed)
        reviewed_total += len(reviewed)
        print(f"    day {i}: routed {len(routed):>3} (incl. backlog), reviewed {len(reviewed):>2}, waiting {len(waiting):>3}, "
              f"wrong among waiting {sum(not r.correct for r in waiting):>2}, wrong auto-accepted {sum(not r.correct for r in auto):>2}")
    waiting_wrong = sum(not r.correct for r in backlog)
    return reviewed_total, caught, waiting_wrong


def main(argv: list[str] | None = None) -> None:
    world = tenancy_world()
    valid = generate(world, 3000, 0, 11)
    thresholds = calibrate(valid, TARGET, MIN_N)
    table = risk_table(valid)
    week = generate(world, 1500, 1, 101)
    days = split(week, 5)

    print(f"== A. why records go to a person (week 1, {len(week)} records, per-segment cut-offs)")
    reasons = Counter(route(r, thresholds) for r in week)
    for k in ("auto", "low confidence", "no threshold", "conflict"):
        print(f"  {k:<15} {reasons[k]:>5} ({reasons[k] / len(week):.1%})")
    print(f"  one reviewer team reads {CAPACITY} a day; the week brings {len(week) - reasons['auto']} to read, "
          f"{(len(week) - reasons['auto']) / 5:.0f} a day")

    print(f"\n== B. a queue in arrival order against a queue ordered by estimated risk, {CAPACITY} reviews a day")
    a = day_report("arrival order", days, thresholds, table, "arrival")
    b = day_report("highest estimated risk first", days, thresholds, table, "risk")
    print(f"  arrival order: reviewed {a[0]}, errors caught {a[1]}, errors still waiting at the end of the week {a[2]}")
    print(f"  risk order:    reviewed {b[0]}, errors caught {b[1]}, errors still waiting at the end of the week {b[2]}")

    print("\n== C. anti-pattern: route on confidence alone and ignore disagreeing sources")
    wrong_auto = lambda use: sum(not r.correct for r in week if route(r, thresholds, use_conflict=use) == "auto")
    conflicts = [r for r in week if r.conflict]
    print(f"  {len(conflicts)} records in week 1 had two sources that disagree; {sum(not r.correct for r in conflicts)} of them were wrong")
    print(f"  errors accepted without review: {wrong_auto(False)} when routing on confidence alone, {wrong_auto(True)} when a conflict always goes to a person")

    print("\n== D. the model also quotes its evidence; code checks the quote against the source text")
    source = "Receipt no. 4471. Received from the tenant: 640.00 for the month of March. Signed on 5 March."
    cases = [("amount", "640.00", "Received from the tenant: 640.00"), ("month", "March", "for the month of  March"),
             ("signed on", "5 April", "Signed on 5 April"), ("payer", "the tenant", "")]
    for name, value, quote in cases:
        ok = evidence_found(source, quote)
        print(f"  {name:<10} value {value!r:<12} quote {quote!r:<40} -> {'quote found' if ok else 'send to a person: quote not in the source'}")


if __name__ == "__main__":
    main(sys.argv[1:])
