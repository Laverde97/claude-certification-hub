"""A deterministic mock extractor (a teaching model, not Claude).

Its rules are choices made for this unit:

- with no follow-up information it repeats its first attempt;
- it corrects a fixable fault only when the follow-up carries the document, the failed
  extraction and an error that names an affected field;
- it cannot produce a value that is not in the document, but if the schema does not allow
  null and the follow-up insists, it invents one;
- if the follow-up insists that items must add up to the total and the document itself is
  inconsistent, it alters an amount so that they do.
"""
from __future__ import annotations

import copy
import json

from .corpus import CORPUS

AFFECTED = {"date-format": ("issue_date",), "swapped-ids": ("invoice_id", "po_number"),
            "missed-line": ("line_items",), "text-amounts": ("line_items[0].amount", "line_items[1].amount")}


def first_attempt(doc_id: str, nullable: bool = True) -> dict:
    entry = CORPUS[doc_id]
    out = copy.deepcopy(entry["faithful"])
    fault = entry["fault"]
    if fault == "date-format":
        out["issue_date"] = "3 May 2026"
    elif fault == "swapped-ids":
        out["invoice_id"], out["po_number"] = out["po_number"], out["invoice_id"]
    elif fault == "missed-line":
        del out["line_items"][-1]
        out["calculated_total"] = round(sum(x["amount"] for x in out["line_items"]), 2)
    elif fault == "text-amounts":
        for line in out["line_items"]:
            line["amount"] = f"{line['amount']:.2f}"
    elif fault == "absent-po" and not nullable:
        out["po_number"] = ""
    return out


def build_followup(document: str | None, previous: dict | None, errors: list[dict] | None) -> dict:
    return {"document": document, "previous": previous, "errors": errors}


def render_followup(request: dict) -> str:
    """The follow-up written as one new, self-contained user message."""
    errors = "\n".join(f"- {e['field']}: {e['message']}" for e in request["errors"])
    return ("The extraction below failed validation. Extract again from the document.\n"
            "Correct only what the document supports; do not invent or adjust values.\n"
            f"<document>\n{request['document']}\n</document>\n"
            f"<failed_extraction>\n{json.dumps(request['previous'])}\n</failed_extraction>\n"
            f"<validation_errors>\n{errors}\n</validation_errors>")


def extract(doc_id: str, request: dict | None = None, nullable: bool = True) -> dict:
    if request is None or not all(request.get(k) for k in ("document", "previous", "errors")):
        previous = (request or {}).get("previous")
        return copy.deepcopy(previous) if previous else first_attempt(doc_id, nullable)
    entry = CORPUS[doc_id]
    fault = entry["fault"]
    named = {e["field"] for e in request["errors"]}
    out = copy.deepcopy(request["previous"])
    if named & set(AFFECTED.get(fault, ())):
        return copy.deepcopy(entry["faithful"])
    if fault == "absent-po" and "po_number" in named and not nullable:
        out["po_number"] = "PO-0001"  # invented: it has the right form and no source
    if fault == "source-conflict" and "line_items" in named:
        gap = round(out["stated_total"] - sum(x["amount"] for x in out["line_items"]), 2)
        out["line_items"][-1]["amount"] = round(out["line_items"][-1]["amount"] + gap, 2)  # altered
        out["calculated_total"] = out["stated_total"]
        out["conflict_detected"] = False
    return out
