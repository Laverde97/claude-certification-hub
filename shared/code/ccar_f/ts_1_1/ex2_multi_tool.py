"""Example 2 — several tools, a dispatch registry and parallel tool calls.

Run: python3 -m ccar_f.ts_1_1.ex2_multi_tool

What is new compared with example 1:
  * a registry maps tool names to implementations (no if/elif chain to maintain);
  * the model may emit several tool_use blocks in ONE response (parallel tool use);
    every result goes back in ONE user message, one tool_result per tool_use id;
  * the model, not our code, decides the order of the investigation: after seeing the
    orders it chooses to track only the order that has a shipment.
"""
from __future__ import annotations

import json
import sys

from .mock_client import MOCK_MODEL, TextBlock, ThinkingBlock, ToolUseBlock, Turn, make_client
from .tools import IMPLEMENTATIONS, definitions

SYSTEM = (
    "You are the support assistant of Brisa Outdoor Co. Identify the customer by email, "
    "then investigate with the available tools. Answer only with facts returned by tools."
)
TOOLS = definitions("get_customer", "list_orders", "get_shipment", "get_order_status")


def _expect_two_results(results: list[dict]) -> None:
    # Checked by the mock when turn 3 is requested: turn 2's two calls were answered together.
    assert len(results) == 2, "parallel calls must be answered in one user message"


SCRIPT = [
    # Turn 1: a short preamble, then a tool call. Text next to tool_use does NOT mean "finished".
    Turn([TextBlock("Let me find your account first."),
          ToolUseBlock("toolu_11", "get_customer", {"email": "ana.rios@example.com"})], "tool_use"),
    # Turn 2: two independent calls in parallel, in the same response. Current models may also
    # return (possibly empty) thinking blocks: the loop appends them back unchanged.
    Turn([ThinkingBlock(),
          ToolUseBlock("toolu_12", "list_orders", {"customer_id": "CU-7731"}),
          ToolUseBlock("toolu_13", "get_order_status", {"order_id": "BR-1043"})], "tool_use"),
    # Turn 3: model-driven next step, based on what turn 2 returned.
    Turn([ToolUseBlock("toolu_14", "get_shipment", {"shipment_id": "SH-5501"})], "tool_use",
         expect=_expect_two_results),
    Turn([TextBlock("You have two orders. BR-1042 (trail tent) is in transit with Rapid Parcel, "
                    "ETA 2026-11-28. BR-1043 (headlamp) is still being processed and has not shipped yet.")],
         "end_turn"),
]


def execute(block) -> dict:
    """Run one tool_use block and build its tool_result."""
    fn = IMPLEMENTATIONS[block.name]
    output = fn(**block.input)
    return {"type": "tool_result", "tool_use_id": block.id, "content": json.dumps(output)}


def run_agent(client, user_message: str) -> tuple[str, list[dict]]:
    messages = [{"role": "user", "content": user_message}]
    while True:
        response = client.messages.create(model=MOCK_MODEL, max_tokens=16000, system=SYSTEM,
                                          tools=TOOLS, messages=messages)
        calls = [b for b in response.content if b.type == "tool_use"]
        print(f"[model] stop_reason={response.stop_reason} tool_calls={[c.name for c in calls]}")
        messages.append({"role": "assistant", "content": response.content})
        if response.stop_reason == "end_turn":
            return "".join(b.text for b in response.content if b.type == "text"), messages
        if response.stop_reason != "tool_use":
            raise RuntimeError(f"Unhandled stop_reason: {response.stop_reason}")
        # Independent calls could run concurrently; results still return in one message.
        messages.append({"role": "user", "content": [execute(c) for c in calls]})


def main(argv: list[str]) -> None:
    client = make_client(SCRIPT, live="--live" in argv)
    answer, history = run_agent(client, "I'm ana.rios@example.com. What's going on with my orders, especially BR-1043?")
    print(f"[final] {answer}")
    print(f"[stats] model calls={len(history) // 2} history_messages={len(history)}")


if __name__ == "__main__":
    main(sys.argv[1:])
