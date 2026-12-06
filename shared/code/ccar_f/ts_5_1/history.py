"""A stateless reply model and two compaction strategies. Every turn and fact is invented."""
from __future__ import annotations

import re

CASE = {
    "claim": "DW-7731",
    "purchase_date": "2024-08-14",
    "deposit": "45.00",
    "promise": "technician within 5 working days",
}

TURNS = [
    {"role": "user", "text": "Claim DW-7731: my dishwasher stopped. I bought it on 2024-08-14."},
    {"role": "assistant", "text": "Thanks. Warranty covers 24 months, so you are inside it. Has anyone been out yet?"},
    {"role": "user", "text": "No. I paid a 45.00 call-out deposit and was promised a technician within 5 working days."},
    {"role": "assistant", "text": "Understood, I will check the visit slots."},
    {"role": "user", "text": "Also the door seal looks cracked, if that matters."},
    {"role": "assistant", "text": "I will note the seal. Anything else before I book?"},
    {"role": "user", "text": "No, go ahead."},
]


def render(messages: list[dict]) -> str:
    return "\n".join(f'{m["role"]}: {m["text"]}' for m in messages)


def vague_summary(messages: list[dict]) -> dict:
    """A summariser that keeps the topics and drops the figures (the failure the page describes)."""
    return {"role": "user", "text": "Summary: the customer reported a broken dishwasher, discussed warranty "
                                    "and a deposit, and was told a visit would be arranged."}


def compact(messages: list[dict], keep_last: int, summary: dict) -> list[dict]:
    return [summary] + messages[-keep_last:]


def reply(request_messages: list[dict], question: str) -> str:
    """Mock model: answers only from text that is in the request. It has no memory of its own."""
    if "claim number" in question:
        found = re.search(r"\b[A-Z]{2}-\d{4}\b", render(request_messages))
        return f"Your claim is {found.group(0)}." if found else "I do not have a claim number in this conversation."
    if "deposit" in question:
        found = re.search(r"\b(\d+\.\d{2}) call-out deposit", render(request_messages))
        return f"You paid {found.group(1)}." if found else "I do not see a deposit amount."
    return "I cannot tell."


def survives(context: str, case: dict = CASE) -> dict[str, bool]:
    return {k: v in context for k, v in case.items()}
