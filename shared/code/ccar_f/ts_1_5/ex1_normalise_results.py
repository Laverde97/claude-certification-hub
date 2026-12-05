"""Example 1 — PostToolUse: normalise heterogeneous MCP data before the model sees it.

Run: python3 -m ccar_f.ts_1_5.ex1_normalise_results

Two MCP servers describe the same order differently: a Unix timestamp and a numeric status
code on one side, an ISO 8601 timestamp with a UTC offset and an upper-case state on the
other. A PostToolUse hook matched on "^mcp__" rewrites both into one shape (UTC ISO 8601,
named status, amounts in currency units) through updatedToolOutput. The tools are unchanged;
only what the model sees is normalised.
"""
from __future__ import annotations

import json
import sys

from ..ts_1_1.mock_client import TextBlock, ToolUseBlock, Turn
from .hooks import Agent, HookMatcher, normalise_mcp_output


def script() -> list[Turn]:
    return [Turn([ToolUseBlock("t1", "mcp__orders__get_order", {"order_id": "BR-7001"}),
                  ToolUseBlock("t2", "mcp__shipping__get_shipment", {"order_id": "BR-7001"})], "tool_use"),
            Turn([TextBlock("BR-7001 shipped on 2026-03-21.")], "end_turn")]


def main(argv: list[str]) -> None:
    for label, hooks in (("no hook  ", {}), ("with hook", {"PostToolUse": [HookMatcher("^mcp__", [normalise_mcp_output])]})):
        agent = Agent(hooks=hooks)
        agent.run("When did BR-7001 ship and what is its status?", script())
        for shown in agent.seen_by_model:
            print(f"[{label}] {json.dumps(shown, sort_keys=True)}")


if __name__ == "__main__":
    main(sys.argv[1:])
