"""Example 4 — when a hook is not a guarantee: failures, matchers and precedence.

Run: python3 -m ccar_f.ts_1_5.ex4_failure_modes

  A. a buggy hook raises: by default the call goes ahead (fail open); on_failure="block"
     makes it fail closed;
  B. a matcher written as "mcp__payments" is an exact string and matches no tool; the regex
     "^mcp__payments__" matches the refund tool;
  C. two hooks disagree (allow vs deny): deny wins.
"""
from __future__ import annotations

import sys

from .hooks import Agent, HookMatcher, block_large_refunds


def buggy(input_data, tool_use_id, context):
    raise KeyError("amount")                     # e.g. the hook reads a field that was renamed


def allow_all(input_data, tool_use_id, context):
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "allow"}}


REFUND = ("mcp__payments__process_refund", {"order_id": "BR-7003", "amount": 950.0})


def outcome(hooks: dict) -> str:
    agent = Agent(hooks=hooks)
    agent.call_tool(*REFUND, "x1")
    return "executed" if agent.executed else "blocked"


def main(argv: list[str]) -> None:
    print(f"[A buggy hook, default      ] {outcome({'PreToolUse': [HookMatcher('mcp__payments__process_refund', [buggy])]})}")
    print(f"[A buggy hook, on_failure=block] {outcome({'PreToolUse': [HookMatcher('mcp__payments__process_refund', [buggy], on_failure='block')]})}")
    print(f"[B matcher 'mcp__payments'   ] {outcome({'PreToolUse': [HookMatcher('mcp__payments', [block_large_refunds])]})}")
    print(f"[B matcher '^mcp__payments__'] {outcome({'PreToolUse': [HookMatcher('^mcp__payments__', [block_large_refunds])]})}")
    print(f"[C allow + deny              ] {outcome({'PreToolUse': [HookMatcher('*', [allow_all, block_large_refunds])]})}")


if __name__ == "__main__":
    main(sys.argv[1:])
