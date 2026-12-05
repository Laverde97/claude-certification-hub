"""Context-budget simulator for a multi-phase task: verbose discovery inline or delegated to an Explore-style subagent.

TEACHING MODEL with a made-up window. Documented facts reproduced: a subagent works in its own context and returns only its summary;
the built-in Explore subagent is read-only. Everything numeric (window, phase sizes, summary size) is a teaching choice.
"""
from __future__ import annotations

from dataclasses import dataclass

from .fixtures import DELEGATION_PROMPT_TOKENS, PHASES, STARTUP_TOKENS, SUMMARY_TOKENS, WINDOW_TOKENS


@dataclass
class Step:
    phase: str
    added: int
    total: int
    status: str            # "ok" or "exhausted"


def run(delegate_discovery: bool, summary_tokens: int = SUMMARY_TOKENS, window: int = WINDOW_TOKENS,
        phases: list[tuple[str, int]] | None = None) -> list[Step]:
    total = STARTUP_TOKENS
    steps: list[Step] = []
    for i, (name, cost) in enumerate(PHASES if phases is None else phases):
        added = cost
        if i == 0 and delegate_discovery:
            added = DELEGATION_PROMPT_TOKENS + summary_tokens      # the subagent's own reading never enters this context
            name = "discovery, delegated: prompt and summary only"
        total += added
        status = "ok" if total <= window else "exhausted"
        steps.append(Step(name, added, total, status))
        if status == "exhausted":
            break
    return steps


def subagent_own_context(window: int = WINDOW_TOKENS) -> tuple[int, str]:
    """The subagent reads the same material in its own window."""
    used = PHASES[0][1] + DELEGATION_PROMPT_TOKENS
    return used, "ok" if used <= window else "exhausted"
