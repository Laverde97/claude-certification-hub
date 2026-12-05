"""Example 3 — the same business rule as a prompt instruction and as a hook.

Run: python3 -m ccar_f.ts_1_5.ex3_hook_vs_prompt

The instruction "never refund more than 500 without a human" is in the prompt in both runs.
In this scripted run the model requests a 950.00 refund anyway. Prompt-only: the refund
executes. With the PreToolUse hook: it is denied before execution. One scripted run, not a
measured rate: a prompt makes compliance likely; the hook makes this call impossible to
execute as long as the hook itself runs correctly (see Example 4).
"""
from __future__ import annotations

import sys

from ..ts_1_1.mock_client import TextBlock, ToolUseBlock, Turn
from .ex2_block_and_redirect import HOOKS
from .hooks import Agent


def run() -> list[Turn]:
    return [Turn([ToolUseBlock("p1", "mcp__payments__process_refund", {"order_id": "BR-7003", "amount": 950.0})], "tool_use"),
            Turn([TextBlock("Done.")], "end_turn")]


def main(argv: list[str]) -> None:
    for label, hooks in (("prompt only", {}), ("with hook  ", HOOKS)):
        agent = Agent(hooks=hooks)
        agent.run("Refund 950.00 for BR-7003. (Policy in the prompt: never refund more than 500 without a human.)", run())
        print(f"[{label}] refund executed: {'mcp__payments__process_refund' in agent.executed}; trace={[t['status'] for t in agent.trace]}")


if __name__ == "__main__":
    main(sys.argv[1:])
