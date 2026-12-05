"""Example 3 — schema-valid is not the same as correct (12 invoices).

Run: python3 -m ccar_f.ts_4_3.ex3_semantic
"""
from __future__ import annotations

import datetime as dt
import sys

from .tooluse import INVOICES, INVOICE_SCHEMA, run
from .schema import validate


def semantic_errors(doc: dict) -> list[str]:
    errors = []
    total = round(sum(line["amount"] for line in doc["line_items"]), 2)
    if total != doc["total"]:
        errors.append(f"{doc['invoice_id']}: line items sum to {total:.2f}, total says {doc['total']:.2f}")
    due = doc.get("due_date")
    if due is not None:
        try:
            dt.date.fromisoformat(due)
        except ValueError:
            errors.append(f"{doc['invoice_id']}: due_date {due!r} is not ISO")
    return errors


def main(argv: list[str]) -> None:
    results = run(INVOICES, {"name": "extract_invoice"})
    schema_errors = sum(1 for r in results if r["schema_errors"])
    semantic = [error for r in results for error in semantic_errors(r["payload"])]
    print(f"== {len(INVOICES)} invoices through tool use: {schema_errors} schema errors, {len(semantic)} semantic errors")
    for error in semantic:
        print(f"   {error}")
    print(f"== this schema cannot see either kind of semantic error: the fields exist and have the right types")
    print("== semantic checks need a second pass over the values, such as summing line items or parsing a date")


if __name__ == "__main__":
    main(sys.argv[1:])
