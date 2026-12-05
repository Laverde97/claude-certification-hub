"""A deterministic mock of structured extraction through tool use.

The mock is a teaching model, not Claude. It has three tools, each with a JSON schema,
and three tool_choice settings. Which tool it calls is fixed per document and setting, so
every count in the unit can be reproduced. A tool call here behaves like a call to a
strict tool: its payload is built to fit the schema. Non-strict tool use is not modelled.
"""
from __future__ import annotations

from .schema import validate

AMOUNT = {"type": "object", "required": ["description", "amount"],
          "properties": {"description": {"type": "string"}, "amount": {"type": "number"}},
          "additionalProperties": False}

INVOICE_SCHEMA = {
    "type": "object",
    "required": ["document_type", "invoice_id", "line_items", "total"],
    "properties": {
        "document_type": {"type": "string", "enum": ["invoice"]},
        "invoice_id": {"type": "string"},
        "line_items": {"type": "array", "items": AMOUNT},
        "total": {"type": "number"},
        "due_date": {"type": ["string", "null"]},
    },
    "additionalProperties": False,
}

RECEIPT_SCHEMA = {
    "type": "object",
    "required": ["document_type", "receipt_id", "merchant", "total"],
    "properties": {
        "document_type": {"type": "string", "enum": ["receipt"]},
        "receipt_id": {"type": "string"},
        "merchant": {"type": "string"},
        "total": {"type": "number"},
        "tax": {"type": ["number", "null"]},
    },
    "additionalProperties": False,
}

METADATA_SCHEMA = {
    "type": "object",
    "required": ["source", "page_count", "language"],
    "properties": {
        "source": {"type": "string"},
        "page_count": {"type": "integer"},
        "language": {"type": "string"},
    },
    "additionalProperties": False,
}

TOOLS = {
    "extract_invoice": INVOICE_SCHEMA,
    "extract_receipt": RECEIPT_SCHEMA,
    "extract_metadata": METADATA_SCHEMA,
}


def invoice(number: int, total: float, due: str, *, drift: bool = False) -> dict:
    lines = [{"description": "consulting", "amount": round(total * 0.6, 2)},
             {"description": "materials", "amount": round(total * 0.4, 2)}]
    if drift:
        lines[1]["amount"] = round(lines[1]["amount"] + 10, 2)
    return {"document_type": "invoice", "invoice_id": f"INV-{number:02d}",
            "line_items": lines, "total": total, "due_date": due}


def receipt(number: int, total: float) -> dict:
    return {"document_type": "receipt", "receipt_id": f"RCP-{number:02d}",
            "merchant": f"shop-{number}", "total": total, "tax": round(total * 0.19, 2)}


def note(number: int) -> dict:
    return {"document_type": "note", "note_id": f"NOTE-{number:02d}",
            "title": f"meeting-{number}", "total": 0.0}


INVOICES = [
    invoice(1, 100.0, "2026-03-04"),
    invoice(2, 240.0, "2026-03-11"),
    invoice(3, 90.0, "2026-03-18", drift=True),
    invoice(4, 320.0, "2026-03-25"),
    invoice(5, 75.0, "2026-04-01"),
    invoice(6, 410.0, "2026-04-08"),
    invoice(7, 55.0, "2026-04-15"),
    invoice(8, 180.0, "2026-04-22", drift=True),
    invoice(9, 260.0, "2026-04-29"),
    invoice(10, 130.0, "2026-05-06"),
    invoice(11, 95.0, "4 May 2026"),
    invoice(12, 300.0, "2026-05-20"),
]

MIXED = INVOICES[:6] + [receipt(1, 40.0), receipt(2, 65.0), receipt(3, 22.0), receipt(4, 88.0),
                        note(1), note(2)]

AUTO_TEXT = {"RCP-04", "NOTE-01", "NOTE-02"}
AUTO_WRONG = {"RCP-03": "extract_invoice"}
ANY_WRONG = {"NOTE-01": "extract_invoice", "NOTE-02": "extract_receipt"}


def _wrong_payload(doc: dict, tool: str) -> dict:
    """A schema-valid payload for the wrong tool: the failure is the choice, not the syntax."""
    if tool == "extract_invoice":
        return {"document_type": "invoice", "invoice_id": doc.get("receipt_id", doc.get("note_id", "?")),
                "line_items": [{"description": "purchase", "amount": doc.get("total", 0.0)}],
                "total": doc.get("total", 0.0), "due_date": None}
    if tool == "extract_receipt":
        return {"document_type": "receipt", "receipt_id": doc.get("note_id", "?"),
                "merchant": "unknown", "total": doc.get("total", 0.0), "tax": None}
    return {"source": doc.get("invoice_id", doc.get("receipt_id", "?")), "page_count": 1, "language": "en"}


def expected_tool(doc: dict) -> str:
    return {"invoice": "extract_invoice", "receipt": "extract_receipt", "note": "extract_metadata"}[doc["document_type"]]


def extract(doc: dict, tool_choice) -> dict:
    """Return one result: a text response or a tool call with its payload."""
    kind = doc["document_type"]
    if tool_choice == "auto":
        if doc.get("receipt_id") in AUTO_TEXT or doc.get("note_id") in AUTO_TEXT:
            return {"doc": doc.get("invoice_id") or doc.get("receipt_id") or doc.get("note_id"),
                    "kind": kind, "action": "text", "payload": None}
        tool = AUTO_WRONG.get(doc.get("receipt_id"), expected_tool(doc))
    elif tool_choice == "any":
        tool = ANY_WRONG.get(doc.get("note_id"), expected_tool(doc))
    else:
        tool = tool_choice["name"]
    # A metadata call always returns a metadata object, whatever the document type is.
    fits = tool == expected_tool(doc) and tool != "extract_metadata"
    payload = doc if fits else _wrong_payload(doc, tool)
    return {"doc": doc.get("invoice_id") or doc.get("receipt_id") or doc.get("note_id"),
            "kind": kind, "action": tool, "payload": payload}


def run(docs, tool_choice) -> list[dict]:
    results = []
    for doc in docs:
        result = extract(doc, tool_choice)
        result["schema_errors"] = validate(result["payload"], TOOLS[result["action"]]) if result["payload"] is not None else ["no tool call"]
        result["correct"] = result["action"] == expected_tool(doc)
        results.append(result)
    return results


def summary(results) -> dict:
    return {
        "documents": len(results),
        "tool_calls": sum(1 for r in results if r["payload"] is not None),
        "text": sum(1 for r in results if r["payload"] is None),
        "schema_valid": sum(1 for r in results if r["payload"] is not None and not r["schema_errors"]),
        "correct": sum(1 for r in results if r["correct"]),
    }
