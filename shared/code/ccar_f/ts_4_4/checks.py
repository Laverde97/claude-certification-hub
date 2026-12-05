"""Validation of an extraction, and a rule for whether another attempt can help."""
from __future__ import annotations

import datetime as dt
import re

ID_PATTERNS = {"invoice_id": r"INV-\d{3}", "po_number": r"PO-\d{4}"}


def _error(code: str, field: str, message: str) -> dict:
    return {"code": code, "field": field, "message": message}


def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def computed_total(extraction: dict) -> float | None:
    """The sum worked out by code, or None when an amount is not a number."""
    amounts = [line["amount"] for line in extraction["line_items"]]
    return round(sum(amounts), 2) if all(_is_number(a) for a in amounts) else None


def check(extraction: dict) -> list[dict]:
    """Return specific errors. An empty list means every check passed, not that the data is true."""
    errors = []
    for index, line in enumerate(extraction["line_items"]):
        if not _is_number(line["amount"]):
            errors.append(_error("type", f"line_items[{index}].amount",
                                 f"expected a number, got the text {line['amount']!r}"))
    for field, pattern in ID_PATTERNS.items():
        value = extraction[field]
        if not value:
            errors.append(_error("missing", field, f"no value; expected the form {pattern}"))
        elif not re.fullmatch(pattern, value):
            errors.append(_error("placement", field, f"{value!r} does not have the form {pattern}"))
    try:
        dt.date.fromisoformat(extraction["issue_date"])
    except ValueError:
        errors.append(_error("format", "issue_date", f"{extraction['issue_date']!r} is not YYYY-MM-DD"))
    total = computed_total(extraction)
    if total is not None:
        if total != extraction["calculated_total"]:
            errors.append(_error("arithmetic", "calculated_total",
                                 f"line items add up to {total:.2f}, not {extraction['calculated_total']:.2f}"))
        if total != extraction["stated_total"]:
            errors.append(_error("sum", "line_items",
                                 f"line items add up to {total:.2f}, stated_total is {extraction['stated_total']:.2f}"))
    if extraction["conflict_detected"]:
        errors.append(_error("conflict", "conflict_detected", "the source is reported as inconsistent"))
    return errors


def retry_can_help(error: dict, extraction: dict, source: str) -> bool:
    """A teaching rule: retry what the extractor can correct from the text it was given."""
    code = error["code"]
    if code in ("type", "format", "placement", "arithmetic"):
        return True
    if code == "missing":
        # The label is in the text, so the value was overlooked; otherwise it is not there.
        label = {"invoice_id": "Invoice ", "po_number": "PO number:"}[error["field"]]
        return label in source
    if code == "sum":
        return not extraction["conflict_detected"]
    return False  # a conflict in the source needs a person or another source
