"""A fork simulator: how big is the main conversation after a skill runs, with and without `context: fork`?

TEACHING MODEL. Documented (Claude Code skills documentation, re-verified 2026-11-29; X-02): `context: fork` runs the skill as the
prompt of a new subagent that does NOT receive the conversation history; `agent` picks the subagent type (default general-purpose);
only the subagent's result returns to the main conversation. With `context: fork`, `background` defaults to true. The conversation is not forked: the subagent starts from the skill body alone. What the guide wants it for: keeping a skill's bulky or speculative work (a full code audit, a round of
alternative designs) out of the conversation you return to.

TEACHING CHOICES: size is counted in words, a stand-in for tokens; the tool outputs and the 9,000-word budget are made up; the cues
that flag a skill as needing the conversation are a keyword heuristic. Isolation protects the main context. It is not a saving: the
subagent still reads everything, so the total work is the same.
"""
from __future__ import annotations

from dataclasses import dataclass

CUES = ("we discussed", "earlier in this conversation", "above", "so far", "the last answer", "you just")


@dataclass(frozen=True)
class SimSkill:
    name: str
    body_words: int
    steps: tuple[tuple[str, int], ...]      # (tool, words the tool output adds to whoever ran it)
    result_words: int                       # the final report
    body_text: str = ""

    @property
    def needs_history(self) -> bool:
        return any(c in self.body_text.lower() for c in CUES)


@dataclass
class Run:
    skill: str
    fork: bool
    main_before: int
    main_after: int
    subagent_context: int
    subagent_saw_history: bool
    warnings: list[str]

    @property
    def added_to_main(self) -> int:
        return self.main_after - self.main_before


SKILLS = {
    "audit-codebase": SimSkill("audit-codebase", 60, (("Grep", 900), ("Read", 2600), ("Read", 2100), ("Read", 1700), ("Grep", 600)), 220,
                               "Audit the package and return one short report."),
    "brainstorm-alternatives": SimSkill("brainstorm-alternatives", 45, (("Read", 700), ("Grep", 300)), 180,
                                        "List five alternative designs with pros and cons, then rank them."),
    "explain-last-failure": SimSkill("explain-last-failure", 40, (("Read", 400),), 120,
                                     "Explain the failure we discussed earlier in this conversation and say what you just changed."),
}


def run(skill: SimSkill, history_words: int, fork: bool) -> Run:
    work = skill.body_words + sum(w for _, w in skill.steps) + skill.result_words
    warnings: list[str] = []
    if not fork:
        return Run(skill.name, False, history_words, history_words + work, 0, True, warnings)
    if skill.needs_history:
        warnings.append("the body refers to the conversation, but the forked subagent starts without it: the result will be about nothing")
    invocation = 4                                         # the line that starts the skill
    return Run(skill.name, True, history_words, history_words + invocation + skill.result_words, work, False, warnings)


def turns_until_full(main_words: int, limit: int, per_turn: int = 350) -> int:
    """How many ordinary turns fit before the main context reaches the budget."""
    return max(0, (limit - main_words) // per_turn)
