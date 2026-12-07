"""Example 4: checking what nobody reviews. Uniform against stratified samples, and what reviewed items cannot tell you."""
from __future__ import annotations

import sys
from collections import Counter

from .engine import (TARGET, accuracy, by_segment, calibrate, error_estimate, overall_error, route, stratified_sample,
                     uniform_sample, wilson)
from .world import Rng, generate, tenancy_world


def main(argv: list[str] | None = None) -> None:
    world = tenancy_world()
    valid = generate(world, 3000, 0, 11)
    thresholds = calibrate(valid, TARGET, 10, use_interval=False)   # an eager team: cut-offs from observed accuracy, 10 labels are enough
    week = generate(world, 1500, 1, 101)
    auto = [r for r in week if route(r, thresholds) == "auto"]
    reviewed = [r for r in week if route(r, thresholds) != "auto"]
    true_err = sum(not r.correct for r in auto) / len(auto)
    print(f"== A. week 1: {len(auto)} auto-accepted, {len(reviewed)} read by a person; true error rate of the auto-accepted {true_err:.2%} (known here only because the data is invented)")

    print("\n== B. anti-pattern: measure the error rate on the records people already review")
    print(f"  error rate among reviewed records {1 - accuracy(reviewed):.1%}; among auto-accepted {true_err:.1%}: the reviewed ones are the doubtful ones")

    print("\n== C. a sample of 60 auto-accepted records: uniform against stratified (floor of 5 per segment)")
    sizes = Counter(r.segment for r in auto)
    uni = uniform_sample(auto, 60, Rng(7))
    strat = stratified_sample(auto, by_segment, 60, 5, Rng(7))
    cu, cs = Counter(r.segment for r in uni), Counter(r.segment for r in strat)
    print(f"  {'segment':<42} {'auto':>5} {'uniform':>8} {'stratified':>11}")
    for k in sorted(sizes, key=str):
        print(f"  {k[0] + ' / ' + k[1]:<42} {sizes[k]:>5} {cu[k]:>8} {cs[k]:>11}")
    est = error_estimate(strat, auto, by_segment)
    print(f"  stratified estimate of the error rate: {overall_error(strat, auto, by_segment):.2%} (population-weighted); per segment the 95% interval for the error rate:")
    for k, (n_pop, n, errs, lo, hi) in est.items():
        print(f"    {k[0] + ' / ' + k[1]:<42} {errs} wrong of {n}: {max(lo, 0.0):.1%} to {hi:.1%}")

    print("\n== D. 200 repeated draws of 60: how often does the smallest segment get fewer than 3 records?")
    smallest = min(sizes, key=sizes.get)
    short_uniform = short_strat = 0
    for seed in range(200):
        short_uniform += sum(r.segment == smallest for r in uniform_sample(auto, 60, Rng(1000 + seed))) < 3
        short_strat += sum(r.segment == smallest for r in stratified_sample(auto, by_segment, 60, 5, Rng(1000 + seed))) < 3
    print(f"  smallest segment: {smallest[0]} / {smallest[1]} ({sizes[smallest]} auto-accepted); uniform: {short_uniform} of 200 draws; stratified: {short_strat} of 200 draws")

    print("\n== E. how large must a sample be to say anything? (no wrong record found in the sample)")
    for tolerance in (0.10, 0.05, 0.03):
        n = next(n for n in range(1, 2000) if wilson(n, n)[0] >= 1 - tolerance)
        print(f"  to show an error rate below {tolerance:.0%} with 95% confidence, a sample of {n} with 0 wrong is needed")


if __name__ == "__main__":
    main(sys.argv[1:])
