"""Example 4 — what auto, any and forced tool_choice guarantee, the forced-first pipeline, and the documented 400.

Run: python3 -m ccar_f.ts_2_3.ex4_tool_choice
"""
from __future__ import annotations

import sys

from . import choice
from .pipeline import MODES, run_document

TOOLS = ["extract_metadata", "enrich_entities", "extract_tables"]


def main(argv: list[str]) -> None:
    print("== one conversational intent under each tool_choice")
    intent = {"text": "Happy to help. Which document do you mean?", "any_pick": "enrich_entities"}
    for tc in (choice.auto(), choice.any_(), choice.tool("extract_metadata"), choice.none()):
        response = choice.respond(intent, TOOLS, tc)
        part = response["content"][0]
        what = f"tool_use {part['name']}" if part["type"] == "tool_use" else "text"
        print(f"  {str(tc):42} -> {response['stop_reason']:9} {what:24} issues={choice.validate_response(tc, TOOLS, response)}")
    print("== a response that breaks 'any'")
    print(f"  issues={choice.validate_response(choice.any_(), TOOLS, choice.text('Sure.'))}")
    print("== document pipeline: metadata must come first")
    for mode in MODES:
        print(f"  mode={mode}")
        for doc in ("doc-1", "doc-2", "doc-3"):
            r = run_document(doc, mode)
            flag = "ORDER VIOLATION" if r["enriched_without_metadata"] else "no tool called" if r["no_tool_called"] else \
                "never finishes" if not r["finished"] else "ok"
            print(f"    {doc}: choices={r['turn_choices']} calls={r['calls']} -> {flag}")
    print("== documented restriction on forced choices (consulted 2026-11-28)")
    for model, thinking in (("Claude Sonnet 5.5", None), ("Claude Opus 5", {"type": "adaptive"}), ("Claude Opus 5", {"type": "enabled"})):
        print(f"  {model:18} thinking={thinking}: {choice.request_error(model, choice.tool('extract_metadata'), thinking)}")


if __name__ == "__main__":
    main(sys.argv[1:])
