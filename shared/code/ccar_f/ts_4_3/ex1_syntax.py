"""Example 1 — free-form JSON against tool use with a schema (12 invoices).

Run: python3 -m ccar_f.ts_4_3.ex1_syntax
"""
from __future__ import annotations

import json
import sys

from .tooluse import INVOICES, INVOICE_SCHEMA, run
from .schema import validate

CORRUPTIONS = ("trailing comma", "single quotes", "missing closing brace", "unquoted key")


def free_form(doc: dict, index: int) -> str:
    text = json.dumps(doc)
    if index < 4:
        text = {
            0: text[:-1] + ",}",
            1: text.replace('"', "'"),
            2: text[:-1],
            3: text.replace('"total":', "total:"),
        }[index]
    return text


def main(argv: list[str]) -> None:
    print(f"== {len(INVOICES)} invoices; the instruction says 'return the invoice as JSON'")
    parsed = 0
    failures = []
    for index, doc in enumerate(INVOICES):
        text = free_form(doc, index)
        try:
            json.loads(text)
            parsed += 1
        except json.JSONDecodeError as exc:
            failures.append((doc["invoice_id"], CORRUPTIONS[index], str(exc).split(":")[0]))
    print(f"== free-form text: {parsed} of {len(INVOICES)} parse as JSON ({parsed / len(INVOICES):.2f})")
    for doc_id, kind, where in failures:
        print(f"   {doc_id}: {kind} ({where})")
    results = run(INVOICES, {"name": "extract_invoice"})
    valid = sum(1 for r in results if not r["schema_errors"])
    print(f"== tool use with a JSON schema: {valid} of {len(INVOICES)} tool calls, all {valid} schema-valid ({valid / len(INVOICES):.2f})")
    print(f"== the response is a tool_use block with a parsed object, not a string to parse again: {results[0]['payload']}")
    schema_errors = validate({"document_type": "invoice", "invoice_id": "INV-99", "total": 10.0}, INVOICE_SCHEMA)
    print(f"== a missing line_items field is caught by the schema: {schema_errors}")


if __name__ == "__main__":
    main(sys.argv[1:])
