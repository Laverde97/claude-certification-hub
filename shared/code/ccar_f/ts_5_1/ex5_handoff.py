"""Example 5: what a downstream agent can do with verbose text and with structured findings."""
from __future__ import annotations

import sys

from .handoff import STRUCTURED, VERBOSE, compare, compare_without_metadata, fit, size


def main(argv: list[str] | None = None) -> None:
    print(f"verbose handoff   : {size(VERBOSE)} characters, 2 numbers buried in prose")
    print(f"structured handoff: {size(STRUCTURED[:2])} characters for the same 2 claims")
    a, b = STRUCTURED[0], STRUCTURED[1]
    print("\nWithout metadata :", compare_without_metadata(a, b))
    print("With metadata    :", compare(a, b))
    same = {**b, "data_year": a["data_year"], "method": a["method"]}
    print("Same year/method :", compare(a, same))
    print("\nBudget 420 characters, most relevant first:")
    for item in fit(STRUCTURED, 420):
        print(f'  {item["relevance"]:.1f} {item["claim"]} = {item["value"]} {item["unit"]} ({item["source"]}, {item["data_year"]})')


if __name__ == "__main__":
    main(sys.argv[1:])
