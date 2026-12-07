"""Example 6: the same engine on a different job, warranty claims arriving through three channels."""
from __future__ import annotations

import sys

from .engine import FIXED, MIN_N, TARGET, accuracy, above, by_segment, by_type, calibrate, gate, route, tally
from .world import claims_world, generate


def main(argv: list[str] | None = None) -> None:
    world = claims_world()
    valid = generate(world, 3000, 0, 21)
    print(f"{world.name}: {len(valid)} labelled {world.unit}, overall accuracy {accuracy(valid):.1%}")
    for k, (n, ok) in tally(valid, by_type).items():
        print(f"   {k:<16} {n:>5} records {ok / n:>7.1%}")
    print(f"gate per segment (confidence >= {FIXED}, target {TARGET:.0%}, at least {MIN_N} labels):")
    verdicts = gate(valid, FIXED, TARGET, MIN_N)
    for k, (v, n, p, lo) in verdicts.items():
        print(f"   {k[0] + ' / ' + k[1]:<34} {n:>4} labels, observed {p:>6.1%}, lower end {lo:>6.1%}  {v}")
    thresholds = calibrate(valid, TARGET, MIN_N)
    week = generate(world, 1500, 1, 121)
    auto = [r for r in week if route(r, thresholds) == "auto"]
    print(f"week 1 with per-segment cut-offs: {len(auto)} of {len(week)} accepted without a person, {sum(not r.correct for r in auto)} wrong")
    weak = [r for r in above(week, FIXED) if r.segment == ("call_transcript", "purchase_date")]
    print(f"a single cut-off of {FIXED} would have accepted {len(weak)} call_transcript / purchase_date records, {sum(not r.correct for r in weak)} of them wrong")
    print("No engine code changed: only the stream and the names did.")


if __name__ == "__main__":
    main(sys.argv[1:])
