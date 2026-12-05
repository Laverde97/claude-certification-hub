"""Example 4 — dismissal analysis by category and by detected_pattern.

Run: python3 -m ccar_f.ts_4_4.ex4_dismissals
"""
from __future__ import annotations

import sys

from .findings import findings, next_step, rates


def main(argv: list[str]) -> None:
    items = findings()
    print(f"== {len(items)} findings, {sum(i['dismissed'] for i in items)} dismissed (invented data)")
    print("== by category only")
    for name, (dismissed, raised) in rates(items, "category").items():
        print(f"   {name}: {dismissed}/{raised} dismissed ({dismissed / raised:.0%})")
    print("== by detected_pattern (look closer from 50 % with at least 10 findings)")
    for name, (dismissed, raised) in rates(items, "detected_pattern").items():
        print(f"   {name}: {dismissed}/{raised} ({dismissed / raised:.0%}) -> {next_step(dismissed, raised)}")


if __name__ == "__main__":
    main(sys.argv[1:])
