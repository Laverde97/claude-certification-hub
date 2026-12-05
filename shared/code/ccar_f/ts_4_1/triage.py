"""Category triage: report some categories, skip others, and switch a noisy category off while its prompt is repaired.

TEACHING MODEL. The stages, the disable rule (posted precision under 0.60) and the re-enable bar (0.80 measured on the
category's replay set) are teaching choices. A disabled category keeps running in "shadow" (its output is measured
against the labelled cases and not posted), which is an original explanation of how to improve a prompt without
posting its noise; the guide's skill is the temporary disabling itself.
"""
from __future__ import annotations

from dataclasses import dataclass

from .reviewer import comment_cases, score
from .trust import Config, Week, config, simulate

DISABLE_BELOW = 0.60
REENABLE_AT = 0.80


@dataclass(frozen=True)
class Stage:
    label: str
    cfg: Config
    shadow: str | None = None   # the prompt tried on the disabled comment category, measured and not posted


STAGES: tuple[Stage, ...] = (
    Stage("every category, vague prompt", config("vague", "vague", "vague", "vague", "vague")),
    Stage("every category, vague prompt", config("vague", "vague", "vague", "vague", "vague")),
    Stage("report bugs and security, skip style and patterns; comments still vague", config("vague", "explicit", "explicit")),
    Stage("report bugs and security, skip style and patterns; comments still vague", config("vague", "explicit", "explicit")),
    Stage("comments disabled; shadow trial of the confidence prompt", config(None, "explicit", "explicit"), "confidence"),
    Stage("comments disabled; shadow trial of the explicit prompt", config(None, "explicit", "explicit"), "explicit"),
    Stage("comments re-enabled with the explicit prompt", config("explicit", "explicit", "explicit")),
    Stage("comments re-enabled with the explicit prompt", config("explicit", "explicit", "explicit")),
)


def should_disable(posted_precision: float) -> bool:
    return posted_precision < DISABLE_BELOW


def should_reenable(shadow_mode: str) -> bool:
    return score(shadow_mode, comment_cases()).precision >= REENABLE_AT


def run(stages: tuple[Stage, ...] = STAGES) -> list[Week]:
    return simulate([s.cfg for s in stages])


def never_fixed() -> list[Week]:
    """The alternative: leave everything on with the vague prompt for as many weeks."""
    return simulate([STAGES[0].cfg] * len(STAGES))


def disabled_forever() -> list[Week]:
    """The other alternative: disable the comment category in week 5 and never bring it back."""
    return simulate([s.cfg for s in STAGES[:4]] + [STAGES[4].cfg] * (len(STAGES) - 4))
