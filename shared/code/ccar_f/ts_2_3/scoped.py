"""verify_fact: one narrow check the synthesis role may run itself; anything harder goes back through the coordinator.
Mock data."""
from __future__ import annotations

FACTS = {
    "stat-17": {"statement": "Median onboarding time was 12 days in 2025", "value": 12, "source": "report-A p. 4"},
    "stat-23": {"statement": "Support volume fell 8 percent", "value": 8, "source": "report-B p. 9"},
}


def verify_fact(claim_id: str, value: float) -> dict:
    """Check ONE claim against the curated store. It cannot search, compare sources or calculate."""
    fact = FACTS.get(claim_id)
    if fact is None:
        return {"isError": True, "errorCategory": "validation", "isRetryable": False,
                "description": f"no curated fact with id {claim_id!r}",
                "hint": "claims outside the store are verified by the search role; ask the coordinator"}
    status = "confirmed" if fact["value"] == value else "contradicted"
    return {"isError": False, "status": status, "source": fact["source"], "stored_value": fact["value"]}


def route_verification(request: dict) -> dict:
    """The synthesis agent's decision: the scoped tool for the simple case, the coordinator for the rest."""
    simple = request.get("claim_id") in FACTS and "value" in request and not request.get("needs_new_sources") \
        and not request.get("needs_calculation") and len(request.get("claims", [request.get("claim_id")])) == 1
    if simple:
        return {"route": "verify_fact", "result": verify_fact(request["claim_id"], request["value"])}
    return {"route": "coordinator", "handoff": {
        "need": "verification that needs more than one lookup",
        "claims": request.get("claims", [request.get("claim_id")]),
        "reason": [r for r in ("claim not in the curated store" if request.get("claim_id") not in FACTS else "",
                               "needs new sources" if request.get("needs_new_sources") else "",
                               "needs a calculation" if request.get("needs_calculation") else "",
                               "several claims" if len(request.get("claims", [])) > 1 else "") if r]}}
