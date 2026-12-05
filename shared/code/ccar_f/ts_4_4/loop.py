"""Two retry policies over the same documents."""
from __future__ import annotations

from .checks import check, retry_can_help
from .corpus import CORPUS
from .extractor import build_followup, extract


def run(doc_id: str, policy: str = "classified", max_attempts: int = 3, nullable: bool = True) -> dict:
    """policy 'blind' retries on any error; 'classified' only on errors a retry can correct."""
    source = CORPUS[doc_id]["source"]
    result = extract(doc_id, nullable=nullable)
    errors = check(result)
    attempts = 1
    while errors and attempts < max_attempts:
        send = errors
        if policy == "classified":
            send = [e for e in errors if retry_can_help(e, result, source)]
        if not send:
            break
        result = extract(doc_id, build_followup(source, result, send), nullable=nullable)
        errors = check(result)
        attempts += 1
    return {"doc": doc_id, "attempts": attempts, "status": "review" if errors else "accepted",
            "errors": errors, "extraction": result}


def unfaithful(outcome: dict) -> bool:
    """Accepted by every check, yet different from what the document says."""
    return outcome["status"] == "accepted" and outcome["extraction"] != CORPUS[outcome["doc"]]["faithful"]


def summary(outcomes: list[dict]) -> dict:
    return {"calls": sum(o["attempts"] for o in outcomes),
            "accepted": sum(o["status"] == "accepted" for o in outcomes),
            "review": sum(o["status"] == "review" for o in outcomes),
            "accepted_but_wrong": sum(unfaithful(o) for o in outcomes)}
