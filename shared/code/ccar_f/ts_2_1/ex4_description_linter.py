"""Example 4 — lint tool descriptions before they ship.

Run: python3 -m ccar_f.ts_2_1.ex4_description_linter

A retail assistant has find_store and check_stock with one-line descriptions. The linter lists
what each lacks (purpose, input format, example, edge cases, boundary); after the rewrite
nothing is missing and the overlap check is clean. The linter is a crude checklist built on
word patterns: it detects missing parts, not whether the description is good.
"""
from __future__ import annotations

import sys

from .catalog import STORE_AFTER, STORE_BEFORE
from .router import CHECKS, lint_description, lint_overlap


def report(label: str, tools) -> None:
    print(label)
    for t in tools:
        lint = lint_description(t)
        missing = [m for m in lint["missing"]]
        print(f"  {t.name:13} sentences={lint['sentences']}  missing={missing or 'nothing'}")
    overlaps = lint_overlap(tools)
    print(f"  overlap: {overlaps or 'none'}")


def main(argv: list[str]) -> None:
    report("before (one line each)", STORE_BEFORE)
    report("after (rewritten)", STORE_AFTER)
    print("\nthe five checks:")
    for k, v in CHECKS.items():
        print(f"  {k:10} {v}")
    print("\ncheck_stock, after:")
    print("  " + STORE_AFTER[1].description)


if __name__ == "__main__":
    main(sys.argv[1:])
