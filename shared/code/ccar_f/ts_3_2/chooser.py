"""Where does an instruction belong: a skill or CLAUDE.md? And is a personal variant safe?

TEACHING MODEL of judgement, not a product feature. Documented: CLAUDE.md is loaded in every session that includes it (TS 3.1); a
skill's description is in context and its body loads only when the skill is used (Claude Code skills documentation, re-verified
2026-11-29). The guide's rule: what everyone must always follow goes in CLAUDE.md; a procedure someone runs only for a
particular job becomes a skill. The personal-variant guidance (use a different name) is the guide's; the shadowing it avoids follows the documented
order enterprise > personal > project (X-02).

TEACHING CHOICES: the word counts, and the rule that an instruction with both a universal part and a long procedure is split.
"""
from __future__ import annotations

from dataclasses import dataclass

from .registry import Entry, resolve


@dataclass
class Choice:
    where: str
    reason: str
    always_words: int          # words in every session
    on_use_words: int          # words that load only when invoked


def choose(inst: dict) -> Choice:
    every, workflow = inst["every_session"], inst["workflow"]
    if every and workflow:
        return Choice("both: a short rule in CLAUDE.md, the procedure as a skill",
                      "the standard applies everywhere, but the long procedure is only needed when someone runs it",
                      inst["rule_words"] + inst["description_words"], inst["words"])
    if every:
        return Choice("CLAUDE.md (project)" if inst["shared"] else "CLAUDE.md (user)", "a universal standard must be there before anyone asks",
                      inst["words"], 0)
    if workflow:
        place = "skill in .claude/skills/ (committed)" if inst["shared"] else "personal skill in ~/.claude/skills/"
        return Choice(place, "a task-specific workflow: only its description is in context until someone invokes it",
                      inst["description_words"], inst["words"])
    return Choice("nowhere", "neither universal nor a workflow: too vague to act on, and it would still cost context", 0, 0)


def check_personal_variant(name: str, entries: list[Entry]) -> dict:
    """Is `name` a safe name for a personal skill? Looks at what already uses it."""
    taken = [e for e in entries if e.name == name]
    enterprise = [e for e in taken if e.scope == "enterprise"]
    project = [e for e in taken if e.scope == "project"]
    if enterprise:
        verdict = "never runs: an enterprise skill with this name wins over a personal one"
    elif project:
        verdict = (f"shadows the team {project[0].kind} for you only: you silently stop getting the team's version and updates, "
                   "and your results drift from your teammates'")
    elif taken:
        verdict = f"collides with an existing {taken[0].scope} {taken[0].kind}"
    else:
        verdict = "free: nothing else uses this name"
    resolved = resolve(entries + [Entry(name, "skill", "personal", f"~/.claude/skills/{name}/SKILL.md", {}, "")])
    winner = resolved[name].winner
    return {"name": name, "ok": not taken, "verdict": verdict, "wins_for_you": winner.scope if winner else None}


def suggest_name(name: str, entries: list[Entry]) -> str:
    """A different name for a personal variant, such as `review-mine`."""
    candidate, n = f"{name}-mine", 2
    names = {e.name for e in entries}
    while candidate in names:
        candidate, n = f"{name}-mine-{n}", n + 1
    return candidate
