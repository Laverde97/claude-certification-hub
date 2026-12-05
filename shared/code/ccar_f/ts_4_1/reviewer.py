"""A mock reviewer under three prompts, with precision, recall and false positives.

TEACHING MODEL. The three prompts stand for the three approaches the guide contrasts (the wording is this unit's); how each one behaves here is a rule written for
this unit, not a measurement of Claude. In this model every case "looks off" to a reader, so:
  vague        "make sure the comments are right" / "flag anything that looks wrong": flags everything that looks off.
  confidence   "be careful; keep only the findings you are very sure of": the vague reviewer, then drops findings whose
               self-reported confidence is under the threshold. Confidence says how sure the reviewer is that its
               observation holds, not whether the observation is worth reporting.
  explicit     "report a comment only if the code does something other than what it says; report bugs and security
               holes; never report naming, formatting or house-style choices": a categorical rule. It is not an oracle: the "hard" cases show
               where it still errs.
"""
from __future__ import annotations

from dataclasses import dataclass

from .fixtures import CASES, COMMENT_CATEGORIES, REPORT, Case

MODES = ("vague", "confidence", "explicit")
CONFIDENCE_THRESHOLD = 80   # a teaching choice


def flags(case: Case, mode: str, threshold: int = CONFIDENCE_THRESHOLD) -> bool:
    if mode == "vague":
        return True
    if mode == "confidence":
        return case.confidence >= threshold
    if mode == "explicit":
        if case.hard == "miss":
            return False
        if case.hard == "extra":
            return True
        return case.category in REPORT
    raise ValueError(mode)


@dataclass(frozen=True)
class Score:
    flagged: int
    true_positives: int
    false_positives: int
    missed: int

    @property
    def precision(self) -> float:
        return self.true_positives / self.flagged if self.flagged else 0.0

    @property
    def recall(self) -> float:
        real = self.true_positives + self.missed
        return self.true_positives / real if real else 0.0


def score(mode: str, cases: tuple[Case, ...] = CASES, threshold: int = CONFIDENCE_THRESHOLD) -> Score:
    flagged = [c for c in cases if flags(c, mode, threshold)]
    tp = sum(c.real for c in flagged)
    return Score(len(flagged), tp, len(flagged) - tp, sum(c.real for c in cases) - tp)


def comment_cases() -> tuple[Case, ...]:
    return tuple(c for c in CASES if c.category in COMMENT_CATEGORIES)


def mean_confidence(mode: str, cases: tuple[Case, ...], real: bool) -> float:
    xs = [c.confidence for c in cases if flags(c, mode) and c.real == real]
    return sum(xs) / len(xs) if xs else 0.0
