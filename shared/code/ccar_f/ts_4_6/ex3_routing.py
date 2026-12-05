"""Example 3: stated confidence taken on trust, against routing checked on labelled history."""
from __future__ import annotations

import sys

from .routing import FINDINGS, HISTORY, measured, naive, route


def main(argv: list[str] | None = None) -> None:
    print("Labelled history (invented):")
    for category, confidence in HISTORY:
        rate, cases = measured(category, confidence)
        print(f"  {category:<9} stated {confidence:<5} correct {rate:.2f} of {cases}")
    print("\nfinding  category  severity  verdict    stated  naive  checked")
    for f in FINDINGS:
        print(f"{f['id']:<8} {f['category']:<9} {f['severity']:<9} {f['verdict']:<10} "
              f"{f['confidence']:<7} {naive(f):<6} {route(f)}")


if __name__ == "__main__":
    main(sys.argv[1:])
