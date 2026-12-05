"""Example 1 — prompt guidance vs a programmatic prerequisite.

Run: python3 -m ccar_f.ts_1_4.ex1_prompt_vs_gate

The system prompt says "verify the customer before refunding". The scripted model in this
run skips verification and calls process_refund first. With the rule only in the prompt,
the refund is executed. With the prerequisite enforced in code, the call is blocked with a
structured error, the model verifies, and only then is the refund executed. A prompt makes
compliance likely; only code makes it guaranteed. (One scripted run, not a measured rate.)
"""
from __future__ import annotations

import sys

from ..ts_1_1.mock_client import TextBlock, ToolUseBlock, Turn
from .workflow import Workflow

REQUEST = "Order BR-5001 arrived damaged. Please refund it. I'm ana@example.org."


def prompt_only_run() -> list[Turn]:
    """The model skips verification; nothing stops the refund, so the run ends after it."""
    return [Turn([ToolUseBlock("t1", "process_refund", {"order_id": "BR-5001", "amount": 180.0})], "tool_use"),
            Turn([TextBlock("Your refund of 180.00 for BR-5001 is on its way.")], "end_turn")]


def gated_run() -> list[Turn]:
    """The same first move; the gate blocks it, so the model verifies and retries."""
    return [
        Turn([ToolUseBlock("t1", "process_refund", {"order_id": "BR-5001", "amount": 180.0})], "tool_use"),
        Turn([ToolUseBlock("t2", "get_customer", {"email": "ana@example.org"}),
              ToolUseBlock("t3", "lookup_order", {"order_id": "BR-5001"})], "tool_use"),
        Turn([ToolUseBlock("t4", "process_refund", {"order_id": "BR-5001", "amount": 180.0})], "tool_use"),
        Turn([TextBlock("Your refund of 180.00 for BR-5001 is on its way.")], "end_turn"),
    ]


def main(argv: list[str]) -> None:
    for enforce, script in ((False, prompt_only_run()), (True, gated_run())):
        wf = Workflow(enforce=enforce)
        wf.run(REQUEST, script)
        label = "code-enforced prerequisite" if enforce else "prompt-only rule          "
        print(f"[{label}] tool calls={[f'{t['tool']}:{t['status']}' for t in wf.trace]}")
        print(f"[{label}] customer verified at end of run: {wf.state.verified_customer_id is not None}; executed={wf.state.executed}")


if __name__ == "__main__":
    main(sys.argv[1:])
