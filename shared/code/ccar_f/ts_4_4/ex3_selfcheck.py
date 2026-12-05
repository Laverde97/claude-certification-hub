"""Example 3 — calculated_total against stated_total, and conflict_detected.

Run: python3 -m ccar_f.ts_4_4.ex3_selfcheck
"""
from __future__ import annotations

import sys

from .checks import check, computed_total, retry_can_help
from .corpus import CORPUS
from .extractor import first_attempt


def route(doc_id: str, extraction: dict) -> str:
    errors = check(extraction)
    if not errors:
        return "accept"
    source = CORPUS[doc_id]["source"]
    return "retry" if any(retry_can_help(e, extraction, source) for e in errors) else "review"


def main(argv: list[str]) -> None:
    print("== first attempts")
    for doc_id in ("A-01", "A-04", "A-07"):
        x = first_attempt(doc_id)
        print(f"   {doc_id}: stated {x['stated_total']:.2f}, calculated {x['calculated_total']:.2f}, "
              f"conflict_detected {x['conflict_detected']} -> {route(doc_id, x)}")
    slip = {**first_attempt("A-01"), "calculated_total": 190.0}
    print(f"== code recomputes the sum ({computed_total(slip):.2f}) instead of trusting calculated_total ({slip['calculated_total']:.2f})")
    print(f"   {[e['code'] for e in check(slip)]}")
    shifted = {**first_attempt("A-01"), "line_items": [{"description": "tax", "amount": 38.0}],
               "stated_total": 38.0, "calculated_total": 38.0}
    print("== both totals read from the tax column")
    print(f"   errors: {check(shifted)} -> {route('A-01', shifted)}, although the invoice total is 200.00")


if __name__ == "__main__":
    main(sys.argv[1:])
