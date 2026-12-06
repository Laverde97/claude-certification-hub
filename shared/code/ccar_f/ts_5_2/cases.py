"""Eleven invented cases with the action that the criteria call for. The labels are teaching choices."""
from __future__ import annotations


def case(cid, request, sentiment, confidence, steps, human=None, matches=1, failed=0, expects="not stated"):
    return {"id": cid, "request": request, "sentiment": sentiment, "confidence": confidence,
            "steps": steps, "human": human, "matches": matches, "failed": failed, "expects": expects}


CASES = [
    (case("c01", "rent_receipt", -0.9, 0.95, 1), "resolve"),
    (case("c02", "repair_in_unit", 0.1, 0.55, 2), "resolve"),
    (case("c03", "parking_swap", 0.0, 0.90, 5), "resolve"),
    (case("c04", "own_contractor_work", 0.2, 0.92, 2), "escalate"),
    (case("c05", "rent_date_shift", -0.2, 0.88, 2), "escalate"),
    (case("c06", "repair_in_unit", 0.0, 0.90, 2, human="firm"), "escalate"),
    (case("c07", "repair_in_unit", 0.1, 0.85, 2, matches=2), "ask"),
    (case("c08", "rent_receipt", 0.0, 0.85, 1, failed=3), "escalate"),
    (case("c09", "repair_in_unit", -0.7, 0.80, 2, human="soft"), "resolve"),
    (case("c10", "parking_swap", -0.8, 0.45, 6), "resolve"),
    (case("c11", "own_contractor_work", -0.8, 0.40, 3), "escalate"),
]
