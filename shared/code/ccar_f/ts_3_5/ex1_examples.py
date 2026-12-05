"""Example 1 — input/output examples against a prose description: how many readings stay consistent.

Run: python3 -m ccar_f.ts_3_5.ex1_examples
"""
from __future__ import annotations

import sys

from .fixtures import EASY, EXAMPLES, HELD_OUT, QUIRK, TARGET
from .spec import PROSE, all_readings, apply, consistent, held_out_accuracy, memoriser, prose_ok


def table(readings, examples, title: str) -> None:
    print(f"== {title}")
    for k in range(len(examples) + 1):
        alive = consistent(readings, examples[:k])
        last = f"  after {examples[k - 1][0]!r}" if k else "  with no example"
        print(f"{last:42} consistent readings {len(alive):2}, mean held-out accuracy {held_out_accuracy(alive, TARGET, HELD_OUT):.2f}")


def main(argv: list[str]) -> None:
    readings = all_readings()
    print(f"== prose only: {PROSE}")
    shaped = [r for r in readings if all(prose_ok(apply(r, i)) for i, _ in EXAMPLES)]
    print(f"  readings that satisfy the prose: {len(shaped)} of {len(readings)}")
    split = [h for h in HELD_OUT if len({apply(r, h) for r in readings}) > 1]
    print(f"  held-out inputs on which the readings disagree: {len(split)} of {len(HELD_OUT)}")
    for h in HELD_OUT:
        print(f"    {h!r}: {len({apply(r, h) for r in readings})} different outputs")
    table(readings, EXAMPLES, "examples chosen to cover the open decisions")
    table(readings, EASY, "examples that all look alike (plain two-word names)")
    print("== the survivor against the reading the author had in mind")
    final = consistent(readings, EXAMPLES)
    print(f"  survivor: {final[0].label}; intended: {TARGET.label}; same: {final[0] == TARGET}")
    print("== too many examples: a legacy record that follows no reading is added")
    noisy = EXAMPLES + [QUIRK]
    alive = consistent(readings, noisy)
    print(f"  after {QUIRK[0]!r}: {len(alive)} consistent readings")
    ok = sum(memoriser(noisy, h) == apply(TARGET, h) for h in HELD_OUT)
    print(f"  fallback that copies the examples gets {ok} of {len(HELD_OUT)} held-out inputs right")
    ok2 = sum(apply(final[0], h) == apply(TARGET, h) for h in HELD_OUT)
    print(f"  the clean examples, with the legacy record left out, get {ok2} of {len(HELD_OUT)} right")


if __name__ == "__main__":
    main(sys.argv[1:])
