"""Eight short invoices and what the mock extractor does with each one (teaching choices).

Each entry has the source text the extractor is given, the faithful extraction, and the
fault planted in the first attempt. Nothing here measures any model.
"""
from __future__ import annotations


def _record(invoice_id, po_number, issue_date, amounts, stated_total, conflict=False):
    return {"invoice_id": invoice_id, "po_number": po_number, "issue_date": issue_date,
            "line_items": [{"description": f"item {i}", "amount": a} for i, a in enumerate(amounts, 1)],
            "stated_total": stated_total, "calculated_total": round(sum(amounts), 2),
            "conflict_detected": conflict}


def _source(invoice_id, po_number, date_text, amounts, total):
    po = f"PO number: {po_number}" if po_number else "Order approved by e-mail."
    items = "\n".join(f"item {i}: {a:.2f}" for i, a in enumerate(amounts, 1))
    return f"Invoice {invoice_id}\n{po}\nDate: {date_text}\n{items}\nTotal: {total:.2f}"


def _doc(invoice_id, po_number, date_text, iso, amounts, total, fault=None):
    return {"source": _source(invoice_id, po_number, date_text, amounts, total),
            "faithful": _record(invoice_id, po_number, iso, amounts, total,
                                conflict=round(sum(amounts), 2) != total),
            "fault": fault}


CORPUS = {
    "A-01": _doc("INV-101", "PO-7001", "2026-05-02", "2026-05-02", [120.0, 80.0], 200.0),
    "A-02": _doc("INV-102", "PO-7002", "3 May 2026", "2026-05-03", [60.0, 40.0], 100.0, "date-format"),
    "A-03": _doc("INV-103", "PO-7003", "2026-05-04", "2026-05-04", [250.0], 250.0, "swapped-ids"),
    "A-04": _doc("INV-104", "PO-7004", "2026-05-05", "2026-05-05", [90.0, 60.0, 50.0], 200.0, "missed-line"),
    "A-05": _doc("INV-105", "PO-7005", "2026-05-06", "2026-05-06", [75.0, 25.0], 100.0, "text-amounts"),
    "A-06": _doc("INV-106", None, "2026-05-07", "2026-05-07", [310.0], 310.0, "absent-po"),
    "A-07": _doc("INV-107", "PO-7007", "2026-05-08", "2026-05-08", [300.0, 180.0], 500.0, "source-conflict"),
    "A-08": _doc("INV-108", "PO-7008", "2026-05-09", "2026-05-09", [45.0, 55.0], 100.0),
}

FIXABLE = ("A-02", "A-03", "A-04", "A-05")
