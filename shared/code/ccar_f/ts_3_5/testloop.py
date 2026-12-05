"""Two ways to iterate on the same migration script: share the failing-test report, or describe the symptom in prose.

TEACHING MODEL. The implementer is a stand-in: it applies a small catalogue of patches to the configuration. A patch needs
the expected value to be right; it GUESSES a default when the message does not carry one. That one difference, plus the fact
that the suite is re-run after every patch, is what the two loops compare. The counts belong to this catalogue, not to Claude.
"""
from __future__ import annotations

from dataclasses import dataclass

from .suite import FIRST_ATTEMPT, Result, run_suite

UNKNOWN = object()          # the message did not say what the right value is


def apply_patch(cfg: dict, area: str, expected=UNKNOWN) -> None:
    """One patch per area. The naive index in 'dedupe_budget' keys on the login as written: a typical regression."""
    if area == "phone_null":
        cfg["phone_null"] = "null" if expected is None else "empty"      # without the expected value, "" is the usual guess
    elif area == "balance_null":
        cfg["balance_null"] = "zero"
    elif area == "balance_blank":
        cfg["balance_blank"] = "zero"
    elif area == "dedupe_budget":
        cfg["dedupe"], cfg["dedupe_key"] = "index", "raw"
    elif area == "dedupe_case":
        cfg["dedupe_key"] = "lower"
    else:
        raise ValueError(f"no patch for {area}")


@dataclass
class Round:
    label: str
    failing: list[Result]


def report_loop(max_rounds: int = 6) -> list[Round]:
    """Each revision receives the whole failing-test report, with the expected values, and patches every area in it."""
    cfg = dict(FIRST_ATTEMPT)
    rounds = [Round("first attempt", [r for r in run_suite(cfg) if not r.passed])]
    while rounds[-1].failing and len(rounds) <= max_rounds:
        for r in rounds[-1].failing:
            apply_patch(cfg, r.area, r.expected)
        rounds.append(Round(f"revision {len(rounds)}", [r for r in run_suite(cfg) if not r.passed]))
    return rounds


@dataclass(frozen=True)
class Message:
    text: str
    area: str
    expected: object = UNKNOWN


PROSE_MESSAGES = [
    Message("The script crashes on customers without a phone.", "phone_null"),
    Message("Customers without a phone now get an empty string; the new schema wants null.", "phone_null", None),
    Message("It crashes when a customer has no balance.", "balance_null"),
    Message("It also crashes on an empty balance.", "balance_blank"),
    Message("The full export of 600 rows takes forever.", "dedupe_budget"),
    Message("Customers whose logins differ only in case are no longer merged.", "dedupe_case"),
]


def prose_messages_loop(messages: list[Message] = PROSE_MESSAGES) -> list[Round]:
    """One symptom per message, no expected value unless the person happens to state it. The suite is only the referee here:
    the implementer never sees it, but the table shows what the suite would have said after each message."""
    cfg = dict(FIRST_ATTEMPT)
    rounds = [Round("first attempt", [r for r in run_suite(cfg) if not r.passed])]
    for m in messages:
        apply_patch(cfg, m.area, m.expected)
        rounds.append(Round(m.text, [r for r in run_suite(cfg) if not r.passed]))
    return rounds
