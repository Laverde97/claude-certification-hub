"""A mock agent policy that decides what to do with a tool result (a teaching model, not Claude).

Claude decides in context; this deterministic policy fixes the decision table the guide implies,
so that it can be compared with what an agent can do when it receives only "Operation failed".

  structured policy   reads errorCategory / isRetryable and the empty-versus-error distinction
  blind retry         has only isError, so it repeats a failing call up to the budget
  give up             has only isError, so it never repeats and tells the customer to try later
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .errors import parse

BUDGET = 3  # teaching assumption: at most three attempts per call


@dataclass
class Decision:
    action: str      # use, report_empty, retry, correct_input, explain_to_customer, escalate, give_up
    reason: str


def decide(result: dict, attempt: int, policy: str = "structured") -> Decision:
    is_error, payload = parse(result)
    if not is_error:
        if payload is not None and payload.get("count") == 0:
            return Decision("report_empty", "successful query with no matches")
        return Decision("use", "success")
    if policy == "blind":
        return Decision("retry", "no metadata: repeat") if attempt < BUDGET else Decision("give_up", "budget used")
    if policy == "giveup" or payload is None:
        return Decision("give_up", "no metadata: stop")
    category = payload["errorCategory"]
    if category == "transient" and payload["isRetryable"]:
        return Decision("retry", "transient and retryable") if attempt < BUDGET else Decision("escalate", "transient, retry budget used")
    if category == "validation":
        return Decision("correct_input", "fix the input; repeating it unchanged cannot work")
    if category == "business":
        return Decision("explain_to_customer", "business rule; not retryable")
    return Decision("escalate", f"{category}; not retryable")


def customer_text(decision: Decision, result: dict) -> str:
    """What the agent would say to the customer, given its decision."""
    _, payload = parse(result)
    if decision.action in ("use", "report_empty"):
        return "(answers from the data)" if decision.action == "use" else "I searched your account and found no orders."
    if decision.action == "explain_to_customer":
        return payload["customerMessage"]
    if decision.action == "correct_input":
        return "Could you check the order number? It should look like ORD-1234."
    if decision.action == "escalate" and payload and payload["errorCategory"] == "permission":
        return "I cannot access that from this account, so I am passing you to a colleague who can verify it."
    if decision.action == "escalate":
        return "Our order system is not answering right now; I have passed this on and you will get a reply."
    return "Sorry, something went wrong. Please try again later."


@dataclass
class Outcome:
    attempts: int
    decision: Decision
    message: str
    log: list = field(default_factory=list)


def run_call(server, tool: str, args: dict, policy: str = "structured") -> Outcome:
    attempt, log = 0, []
    while True:
        attempt += 1
        result = server.call(tool, args)
        decision = decide(result, attempt, policy)
        log.append((attempt, server.truth[-1], decision.action))
        if decision.action != "retry":
            return Outcome(attempt, decision, customer_text(decision, result), log)
