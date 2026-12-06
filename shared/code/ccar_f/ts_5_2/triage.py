"""A decision model for escalation: the criteria that matter and three proxies that do not.

A case is a dictionary of facts that a reading step is ASSUMED to have extracted from the message.
The numbers (sentiment, self-reported confidence) are invented inputs; nothing here measures a model.
"""
from __future__ import annotations

from dataclasses import dataclass

from .directory import POLICY, Calls, TENANTS

MAX_FAILED_ATTEMPTS = 2


@dataclass
class Decision:
    action: str   # "resolve", "ask" or "escalate"
    reason: str


def decide(case: dict, offered_before: bool = False) -> Decision:
    """Criteria: an explicit demand, a rule only a person can bend, a gap in the rules, no progress."""
    if case["human"] == "firm":
        return Decision("escalate", "customer explicitly asked for a person")
    if case["failed"] >= MAX_FAILED_ATTEMPTS:
        return Decision("escalate", "no meaningful progress after repeated failures")
    rule = POLICY[case["request"]]
    if rule == "silent":
        return Decision("escalate", "policy is silent on this request")
    if rule == "needs_exception":
        return Decision("escalate", "policy rule needs an exception only a person can grant")
    if case["human"] == "soft" and offered_before:
        return Decision("escalate", "customer repeated the preference after an offer")
    if case["matches"] != 1:
        return Decision("ask", f"{case['matches']} matching records: ask for another identifier")
    return Decision("resolve", "within policy and capability")


# Three proxies that look sensible and are not tied to what decides the right action.
def by_sentiment(case: dict) -> str:
    return "escalate" if case["sentiment"] < -0.5 else "resolve"


def by_confidence(case: dict) -> str:
    return "escalate" if case["confidence"] < 0.7 else "resolve"


def by_complexity(case: dict) -> str:
    return "escalate" if case["steps"] >= 4 else "resolve"


def investigate_first(case: dict, calls: Calls) -> Decision:
    """The anti-pattern: look the customer up before honouring a request for a person."""
    for tenant in TENANTS[:1]:
        calls.read_account(tenant["id"])
        calls.read_tickets(tenant["id"])
    calls.find_tenant("A. Mendoza")
    return decide(case)


def menu_offer(decision: Decision) -> str:
    """The anti-pattern: turning the offer into a choice for someone who did not ask for one."""
    return "Would you like me to fix this, or would you prefer to speak to a person?"


def reply(decision: Decision, frustrated: bool = False) -> str:
    if decision.action == "escalate":
        return "I am passing you to a colleague now, with the details so far."
    if decision.action == "ask":
        return "I found more than one record. Could you give me your unit number?"
    lead = "I am sorry this has been frustrating. " if frustrated else ""
    return lead + "I can fix this right now; shall I go ahead?"
