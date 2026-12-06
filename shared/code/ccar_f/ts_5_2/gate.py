"""A mock of the two human-in-the-loop channels the Agent SDK documents. It is NOT the SDK.

Results are loosely modelled on the documented ones: the real allow result carries `updatedInput`, and in a
subagent the clarifying-question tool is simply unavailable (here shown as a denial for simplicity).

It checks the documented limits on a clarifying question and returns allow/deny results loosely
modelled on the documented ones, so that the logic of an approval gate can be run offline.
"""
from __future__ import annotations

MAX_QUESTIONS = 4
MIN_OPTIONS, MAX_OPTIONS = 2, 4
MAX_HEADER = 12


def check_question_set(questions: list[dict]) -> list[str]:
    """Return the limits a set of clarifying questions breaks (documented limits, consulted 2026-12-06)."""
    problems = []
    if not 1 <= len(questions) <= MAX_QUESTIONS:
        problems.append(f"{len(questions)} questions (allowed 1-{MAX_QUESTIONS})")
    for q in questions:
        if not MIN_OPTIONS <= len(q["options"]) <= MAX_OPTIONS:
            problems.append(f"{q['header']!r}: {len(q['options'])} options (allowed {MIN_OPTIONS}-{MAX_OPTIONS})")
        if len(q["header"]) > MAX_HEADER:
            problems.append(f"{q['header']!r}: header over {MAX_HEADER} characters")
    return problems


def can_use_tool(tool: str, tool_input: dict, approved: set[str], in_subagent: bool = False) -> dict:
    """Allow, deny with a message the agent can read, or refuse a question asked from a subagent."""
    if tool == "AskUserQuestion":
        if in_subagent:
            return {"behavior": "deny", "message": "clarifying questions are not available in subagents"}
        problems = check_question_set(tool_input["questions"])
        if problems:
            return {"behavior": "deny", "message": "; ".join(problems)}
        return {"behavior": "allow", "answered": True}
    if tool in approved:
        return {"behavior": "allow"}
    return {"behavior": "deny", "message": f"{tool} was not approved by the user"}
