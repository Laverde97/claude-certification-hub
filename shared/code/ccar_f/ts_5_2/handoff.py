"""What the person receives when a case is escalated, so that they do not have to start again."""
from __future__ import annotations

from .triage import Decision


def handoff_note(case: dict, decision: Decision, verified: dict[str, str], tried: list[str]) -> dict:
    return {
        "why_escalated": decision.reason,
        "request": case["request"],
        "verified": verified,
        "already_tried": tried,
        "customer_expects": case.get("expects", "not stated"),
    }


def bare_note(case: dict) -> dict:
    """The anti-pattern: a transfer that carries only the request."""
    return {"request": case["request"]}


def questions_left_for_person(note: dict, needed: tuple[str, ...] = ("why_escalated", "verified", "already_tried", "customer_expects")) -> list[str]:
    """What the person must ask or look up again because the note did not say."""
    return [k for k in needed if k not in note]
