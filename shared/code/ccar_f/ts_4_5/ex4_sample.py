"""Example 4 — refine on a sample before the large batch (all figures invented).

Run: python3 -m ccar_f.ts_4_5.ex4_sample
"""
from __future__ import annotations

import sys

from .sample import KINDS, campaign, failures, first_n, per_kind, population


def main(argv: list[str]) -> None:
    print(f"{len(population())} documents; kinds: {', '.join(KINDS)}")
    for label, docs in (("first 30 to arrive", first_n(30)), ("10 of each kind", per_kind(10))):
        print(f"== sample, {label}: v1 fails {len(failures(docs, 1))} of {len(docs)}")
    for label, args in (("v1 straight to batch", (1,)), ("v2 after two sample rounds", (2, 30, 2))):
        c = campaign(*args)
        print(f"== {label}: first-pass failures {c['failed_first_pass']}, "
              f"batch requests {c['requests']}, cost {c['cost']:.0f} units")


if __name__ == "__main__":
    main(sys.argv[1:])
