"""An escalation section for a system prompt, and a check of which situations its examples cover."""
from __future__ import annotations

REQUIRED = {
    ("escalate", "explicit request"),
    ("escalate", "policy silent"),
    ("escalate", "needs exception"),
    ("escalate", "no progress"),
    ("resolve", "frustrated but covered"),
    ("resolve", "long but covered"),
    ("ask", "several matches"),
}

THIN_RULES = ["Escalate when the case is complex or the tenant is upset."]
THIN_EXAMPLES = [
    ("A tenant writes angrily about a missing receipt", "escalate", "frustrated but covered"),
    ("A request needs six separate steps", "escalate", "long but covered"),
]

RULES = [
    "Escalate at once when the tenant asks for a person, without looking anything up first.",
    "Escalate when the written policy is silent on the request or a rule needs an exception.",
    "Escalate after two failed attempts at the same step.",
    "When the request is covered and the tenant is only frustrated, acknowledge it and offer the fix.",
    "When a lookup returns several records, ask for one more identifier; never choose.",
]
EXAMPLES = [
    ("\"Put me through to the property manager.\"", "escalate", "explicit request"),
    ("Tenant wants to hire their own electrician; the policy mentions only the manager's contractors", "escalate", "policy silent"),
    ("Tenant asks to pay rent three days late; the policy allows a person to waive the date", "escalate", "needs exception"),
    ("The booking tool timed out twice in a row", "escalate", "no progress"),
    ("\"This is the third time I ask for a receipt!\" and receipts are covered", "resolve", "frustrated but covered"),
    ("Parking swap that needs six steps, all covered", "resolve", "long but covered"),
    ("Lookup of \"A. Mendoza\" returns two tenants", "ask", "several matches"),
]


def render(rules: list[str], examples: list[tuple[str, str, str]]) -> str:
    lines = ["ESCALATION CRITERIA"] + [f"{i}. {r}" for i, r in enumerate(rules, 1)] + ["", "EXAMPLES"]
    lines += [f"- {s} -> {a}" for s, a, _ in examples]
    return "\n".join(lines)


def audit(examples: list[tuple[str, str, str]]) -> list[tuple[str, str]]:
    """Situations the model will meet that no example shows."""
    return sorted(REQUIRED - {(a, k) for _, a, k in examples})
