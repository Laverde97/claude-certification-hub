"""A trust model: what developers act on depends on how wrong the whole tool has been, not on one category.

TEACHING MODEL. The guide's claim: one noisy category makes developers doubt the categories that are right. This model
makes that claim countable with three teaching choices, none of them a measurement of real developers:
  - one trust level T per team (initial 0.80), because developers judge "the reviewer", not each category;
  - each week T moves halfway towards the precision of what was posted that week;
  - the share of real findings that are acted on is T.
Each week the reviewer runs once over the fixed cases of fixtures.py.
"""
from __future__ import annotations

from dataclasses import dataclass

from .fixtures import CASES, Case
from .reviewer import flags

INITIAL_TRUST = 0.80
LEARNING_RATE = 0.5

# A configuration maps each category to a prompt mode, or to None when the category is not posted.
Config = dict[str, str | None]
CATEGORIES = ("comment-contradiction", "comment-wording", "bug", "security", "style", "local-pattern")


def config(comments: str | None = None, bug: str | None = None, security: str | None = None,
           style: str | None = None, pattern: str | None = None) -> Config:
    return {"comment-contradiction": comments, "comment-wording": comments, "bug": bug, "security": security,
            "style": style, "local-pattern": pattern}


def posted(cfg: Config, cases: tuple[Case, ...] = CASES) -> list[Case]:
    return [c for c in cases if cfg[c.category] is not None and flags(c, cfg[c.category])]


@dataclass(frozen=True)
class Week:
    number: int
    posted: int
    true_positives: int
    precision: float | None   # None when nothing was posted
    trust: float              # trust at the start of the week
    acted_on: float           # real findings acted on = true positives x trust
    acted_on_bug_security: float


def simulate(configs: list[Config]) -> list[Week]:
    trust, weeks = INITIAL_TRUST, []
    for n, cfg in enumerate(configs, start=1):
        out = posted(cfg)
        tp = sum(c.real for c in out)
        bs = sum(c.real for c in out if c.category in ("bug", "security"))
        prec = tp / len(out) if out else None
        weeks.append(Week(n, len(out), tp, prec, trust, tp * trust, bs * trust))
        if prec is not None:
            trust += LEARNING_RATE * (prec - trust)
    return weeks
