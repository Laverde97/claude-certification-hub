"""Example 2 — tool_choice auto, any and forced, over 12 mixed documents.

Run: python3 -m ccar_f.ts_4_3.ex2_choice
"""
from __future__ import annotations

import sys

from .tooluse import MIXED, run, summary


def main(argv: list[str]) -> None:
    print(f"== {len(MIXED)} documents: 6 invoices, 4 receipts, 2 notes; tools: extract_invoice, extract_receipt, extract_metadata")
    print("== mode                calls  text  schema-valid  right tool")
    for label, choice in (("auto", "auto"), ("any", "any"), ("forced invoice", {"name": "extract_invoice"})):
        s = summary(run(MIXED, choice))
        print(f"   {label:<18} {s['tool_calls']:>5} {s['text']:>5} {s['schema_valid']:>13} {s['correct']:>10}")
    forced = [r for r in run(MIXED, {"name": "extract_invoice"}) if r["kind"] == "receipt"][0]
    print(f"== a receipt forced into the invoice tool is schema-valid but the wrong contract: {forced['payload']}")
    print("== 'any' guarantees a tool call, not the right tool; 'auto' may return text; forcing guarantees one named tool")


if __name__ == "__main__":
    main(sys.argv[1:])
