"""A document pipeline where one tool must run first: extract_metadata before the enrichment tools. Mock tools.

Each document has a scripted `intent` for its first turn (what the mock model would do under auto). The
scripts are assumptions about behaviour that can happen; they do not measure how often it does.
"""
from __future__ import annotations

from . import choice

FIRST_TURN_INTENT = {
    "doc-1": {"tool": "extract_metadata", "input": {"doc": "doc-1"}},
    "doc-2": {"tool": "enrich_entities", "input": {"doc": "doc-2"}},
    "doc-3": {"text": "Let me take a look at this document first.", "any_pick": "enrich_entities"},
}
MODES = ("auto", "any", "forced_first", "forced_always")
MAX_TURNS = 4
TOOLS = ["extract_metadata", "enrich_entities", "extract_tables"]


def _describe(tc: dict) -> str:
    return tc["type"] + (f":{tc['name']}" if "name" in tc else "")


def run_document(doc: str, mode: str) -> dict:
    """Up to MAX_TURNS turns. Turn 1 uses the mode's tool_choice; later turns use auto (or the same forced
    choice again in the anti-pattern mode forced_always)."""
    calls: list[str] = []
    turn_choices: list[str] = []
    metadata = enriched = False
    for turn in range(1, MAX_TURNS + 1):
        if turn == 1:
            tc = {"auto": choice.auto(), "any": choice.any_(), "forced_first": choice.tool("extract_metadata"),
                  "forced_always": choice.tool("extract_metadata")}[mode]
            intent = FIRST_TURN_INTENT[doc]
        else:
            tc = choice.tool("extract_metadata") if mode == "forced_always" else choice.auto()
            intent = {"tool": "enrich_entities", "input": {"doc": doc}} if metadata and not enriched else {"text": "Done."}
        turn_choices.append(_describe(tc))
        response = choice.respond(intent, TOOLS, tc)
        if choice.validate_response(tc, TOOLS, response):
            raise AssertionError("mock model broke its own tool_choice")
        used = [b["name"] for b in response["content"] if b["type"] == "tool_use"]
        if not used:
            break
        for name in used:
            calls.append(name)
            metadata = metadata or name == "extract_metadata"
            enriched = enriched or name == "enrich_entities"
    violation = "enrich_entities" in calls and calls.index("enrich_entities") < (
        calls.index("extract_metadata") if "extract_metadata" in calls else len(calls) + 1)
    return {"doc": doc, "mode": mode, "turn_choices": turn_choices, "calls": calls,
            "enriched_without_metadata": violation, "no_tool_called": not calls,
            "finished": enriched and metadata and not violation and turn <= MAX_TURNS and bool(calls) and not (
                mode == "forced_always")}
