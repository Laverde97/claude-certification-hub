"""Example 2 — PreToolUse: deny a refund over the limit and send the case to a person.

Run: python3 -m ccar_f.ts_1_5.ex2_block_and_redirect

The model asks to refund 950.00. A PreToolUse hook on the refund tool denies it with a
reason the model receives as the tool error ("Refunds above 500 need a human…"). The
refund never executes; the model follows the reason and calls escalate_to_human. A refund
within the limit passes the same hook untouched.
"""
from __future__ import annotations

import sys

from ..ts_1_1.mock_client import TextBlock, ToolUseBlock, Turn
from .hooks import Agent, HookMatcher, block_large_refunds

HOOKS = {"PreToolUse": [HookMatcher("mcp__payments__process_refund", [block_large_refunds])]}


def large_refund() -> list[Turn]:
    return [Turn([ToolUseBlock("r1", "mcp__payments__process_refund", {"order_id": "BR-7003", "amount": 950.0})], "tool_use"),
            Turn([ToolUseBlock("r2", "escalate_to_human", {"summary": "C-100, BR-7003, 950.00, damaged on delivery"})], "tool_use"),
            Turn([TextBlock("A specialist will review your 950.00 refund (ticket HUM-301).")], "end_turn")]


def small_refund() -> list[Turn]:
    return [Turn([ToolUseBlock("s1", "mcp__payments__process_refund", {"order_id": "BR-7001", "amount": 180.0})], "tool_use"),
            Turn([TextBlock("Refunded 180.00.")], "end_turn")]


def main(argv: list[str]) -> None:
    for label, run in (("950.00", large_refund()), ("180.00", small_refund())):
        agent = Agent(hooks=HOOKS)
        agent.run("Please refund my order.", run)
        print(f"[refund {label}] calls={[t['tool'] + ':' + t['status'] for t in agent.trace]} executed={agent.executed}")


if __name__ == "__main__":
    main(sys.argv[1:])
