"""Self-review against an independent review instance, and test generation with and without context.

TEACHING MODEL, AN ILLUSTRATIVE ASSUMPTION. The guide holds that an author's session is a weaker reviewer of its own
changes than a separate instance; the documentation says nothing about it (D-26). The mechanism below
is one story that could explain that statement, not a measurement: the generating session carries the assumptions behind
its code, so a reviewer in the same session accepts what those assumptions justify. Every issue, every assumption and
every count is a teaching choice, and no figure here is a rate of any real model.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Defect:
    key: str
    where: str
    what: str
    rooted_in: str | None = None   # an assumption of the generating session that makes the defect look fine
    needs_ticket: bool = False     # only visible if you know a requirement that is not in the diff


ASSUMPTIONS = {
    "a1": "refund amounts are never negative",
    "a2": "the import file is always trusted and in UTF-8",
    "a3": "all timestamps are in UTC",
    "a4": "every currency has two decimals",
}
DEFECTS = (
    Defect("negative-refund", "orders/refund.py:12", "a negative amount is accepted and pays the customer twice", "a1"),
    Defect("untrusted-import", "orders/import.py:8", "file names from the upload are used in a path without checking", "a2"),
    Defect("local-time", "orders/schedule.py:30", "a cut-off is compared with local time", "a3"),
    Defect("two-decimals", "orders/refund.py:20", "a currency with no decimals is rounded to cents", "a4"),
    Defect("status-typo", "orders/state.py:5", "the status 'shiped' never matches 'shipped'"),
    Defect("range-end", "orders/export.py:44", "the last row is skipped by an off-by-one in the loop"),
    Defect("notify-missing", "orders/refund.py:30", "the ticket asks for a notification and none is sent", needs_ticket=True),
)


def review(shares_context: bool, ticket_in_prompt: bool) -> list[str]:
    """Keys of the defects a reviewer reports. A reviewer that shares the generator's context holds its assumptions
    and its ticket; an independent instance starts with the diff (and the ticket only if it is passed)."""
    holds_ticket = shares_context or ticket_in_prompt
    found = []
    for d in DEFECTS:
        if d.rooted_in is not None and shares_context:
            continue            # the assumption that produced the defect also excuses it
        if d.needs_ticket and not holds_ticket:
            continue
        found.append(d.key)
    return found


# ---- test generation -------------------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Candidate:
    name: str
    scenario: str      # what it checks; two names with the same scenario are duplicates
    value: str         # "valuable" or "low" (a getter, a mock-called assertion, a snapshot)


CANDIDATES = (
    Candidate("expired code is rejected", "expired", "valuable"),
    Candidate("a code past its end date raises", "expired", "valuable"),
    Candidate("percentage code reduces the total", "percentage", "valuable"),
    Candidate("10% off 100 gives 90", "percentage", "valuable"),
    Candidate("two codes cannot be stacked", "stacking", "valuable"),
    Candidate("total never goes below zero", "floor", "valuable"),
    Candidate("rounding at the half-cent boundary", "rounding", "valuable"),
    Candidate("code lookup ignores case", "case", "valuable"),
    Candidate("get_code returns the code", "getter", "low"),
    Candidate("the pricing mock was called once", "mock-call", "low"),
    Candidate("snapshot of the whole order dict", "snapshot", "low"),
    Candidate("empty order with a code", "empty", "valuable"),
)
EXISTING_TESTS = ("expired", "percentage")   # scenarios the suite already covers


@dataclass
class Generation:
    proposed: list[Candidate]
    duplicates: int
    low_value: int
    valuable_new: int
    hand_built_setup: int   # tests that build orders by hand instead of using the fixture


def generate(existing_in_context: bool, standards_loaded: bool) -> Generation:
    proposed = []
    for c in CANDIDATES:
        if existing_in_context and c.scenario in EXISTING_TESTS:
            continue
        if standards_loaded and c.value == "low":
            continue
        proposed.append(c)
    dup = sum(c.scenario in EXISTING_TESTS for c in proposed)
    low = sum(c.value == "low" for c in proposed)
    new = sum(c.value == "valuable" and c.scenario not in EXISTING_TESTS for c in proposed)
    return Generation(proposed, dup, low, new, 0 if standards_loaded else len(proposed))


def standards_reach_the_run(bare: bool, pasted_in_prompt: bool) -> bool:
    """CLAUDE.md applies to a plain `-p` run and is skipped by `--bare`; with `--bare` the standards must be passed explicitly."""
    return (not bare) or pasted_in_prompt
