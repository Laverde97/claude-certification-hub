"""Fixed review cases with ground truth.

TEACHING MODEL. Every case below is invented for this unit. The ground truth is a team's policy decision (what is worth
reporting), the confidence figures are the mock reviewer's made-up self-reported confidence, and the "hard" marks are
teaching choices that keep the explicit prompt from being a perfect oracle. None of them is a measurement of any model.
"""
from __future__ import annotations

from dataclasses import dataclass

# Categories. The team's policy (a teaching choice): comment contradictions, bugs and security issues are worth reporting.
REPORT = ("comment-contradiction", "bug", "security")
SKIP = ("comment-wording", "style", "local-pattern")
COMMENT_CATEGORIES = ("comment-contradiction", "comment-wording")


@dataclass(frozen=True)
class Case:
    cid: str
    category: str
    text: str
    confidence: int          # the mock's self-reported confidence that its observation holds (0-100)
    hard: str | None = None  # "miss": the explicit criterion misses it; "extra": the explicit criterion wrongly matches it

    @property
    def real(self) -> bool:
        """Ground truth: is this worth reporting under the team's policy?"""
        return self.category in REPORT


CASES: tuple[Case, ...] = (
    # comments whose claimed behaviour contradicts the code (real)
    Case("c01", "comment-contradiction", "docstring says 'returns None on a miss'; the code raises KeyError", 92),
    Case("c02", "comment-contradiction", "comment says 'retries 3 times'; the loop runs once", 90),
    Case("c03", "comment-contradiction", "comment says 'sorted ascending'; the code sorts descending", 94),
    Case("c04", "comment-contradiction", "comment says 'inclusive of the end date'; the comparison is <", 85),
    Case("c05", "comment-contradiction", "comment says 'never writes to disk'; the function opens a file for writing", 88),
    Case("c06", "comment-contradiction", "comment says 'amount in cents'; the caller passes dollars", 82),
    Case("c07", "comment-contradiction", "comment says 'thread-safe'; the shared list is mutated with no lock", 72, "miss"),
    Case("c08", "comment-contradiction", "comment says 'idempotent'; a second call sends a second email", 70),
    # comments that are imprecise, dated or terse but do not contradict the code (not worth reporting)
    Case("w01", "comment-wording", "comment says 'loop over users'; it loops over active users only", 91),
    Case("w02", "comment-wording", "comment says 'fast path'; no measurement is cited", 87),
    Case("w03", "comment-wording", "comment names the old class name in prose; the behaviour it describes is unchanged", 93),
    Case("w04", "comment-wording", "comment says 'handle errors'; it does not list which ones", 89),
    Case("w05", "comment-wording", "comment says 'see ticket'; the ticket link is missing", 86),
    Case("w06", "comment-wording", "comment is a sentence fragment but describes the code correctly", 84),
    Case("w07", "comment-wording", "comment says 'returns the total'; the total is rounded, which is not mentioned", 88, "extra"),
    Case("w08", "comment-wording", "comment repeats the function name in other words", 85),
    Case("w09", "comment-wording", "comment says 'TODO tidy'; no owner is named", 83),
    Case("w10", "comment-wording", "comment says 'quick helper'; the helper is 40 lines long", 79),
    Case("w11", "comment-wording", "comment uses 'user' where the code says 'account'", 76),
    Case("w12", "comment-wording", "comment is correct but could be shorter", 74),
    # bugs (real)
    Case("b01", "bug", "off-by-one: the last page of results is dropped", 93),
    Case("b02", "bug", "a None customer name raises inside the export", 90),
    Case("b03", "bug", "the discount is applied twice when two coupons match", 88),
    Case("b04", "bug", "a refund can exceed the original payment", 91),
    Case("b05", "bug", "a cache key omits the locale, so languages mix", 73),
    Case("b06", "bug", "the timeout is read in milliseconds but passed as seconds", 68),
    # security issues (real)
    Case("s01", "security", "SQL built by concatenating a request parameter", 95),
    Case("s02", "security", "a secret token is written to the application log", 92),
    Case("s03", "security", "an upload path is joined without rejecting '..'", 86),
    Case("s04", "security", "an admin route has no authorisation check", 74),
    # minor style (not worth reporting)
    Case("y01", "style", "a variable could have a clearer name", 90),
    Case("y02", "style", "an import is not in alphabetical order", 94),
    Case("y03", "style", "a line is 102 characters long", 92),
    Case("y04", "style", "a for loop could be a comprehension", 88),
    Case("y05", "style", "single quotes where the file mostly uses double", 85),
    Case("y06", "style", "a blank line is missing before a function", 66),
    # local patterns (not worth reporting)
    Case("p01", "local-pattern", "this module returns tuples where others return dataclasses", 87),
    Case("p02", "local-pattern", "this test file builds fixtures inline, unlike its neighbours", 84),
    Case("p03", "local-pattern", "an old-style string format is used in a legacy file", 81),
    Case("p04", "local-pattern", "a helper is duplicated in two sibling scripts", 69),
)
