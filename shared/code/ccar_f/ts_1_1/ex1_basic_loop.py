"""Example 1 — the minimal agentic loop (one tool).

Run (mock, offline):   python3 -m ccar_f.ts_1_1.ex1_basic_loop
Run (live, billed):    python3 -m ccar_f.ts_1_1.ex1_basic_loop --live   # your own key; never run by this project

The whole control flow is decided by `stop_reason`:
  "tool_use"  -> run the requested tool(s), append the results, call the model again
  "end_turn"  -> the model has finished: return its answer
"""
from __future__ import annotations

import json
import sys

from .mock_client import MOCK_MODEL, TextBlock, ToolUseBlock, Turn, make_client
from .tools import IMPLEMENTATIONS, definitions

SYSTEM = "You are the support assistant of Brisa Outdoor Co. Use tools to answer with real data."

# The scripted model decisions for this scenario (mock mode only).
SCRIPT = [
    Turn([ToolUseBlock(id="toolu_01", name="get_order_status", input={"order_id": "BR-1042"})], "tool_use"),
    Turn([TextBlock("Your order BR-1042 (trail tent 2P) has shipped. Its shipment id is SH-5501.")], "end_turn"),
]


def run_agent(client, user_message: str) -> str:
    messages = [{"role": "user", "content": user_message}]  # the conversation history
    tools = definitions("get_order_status")

    while True:
        response = client.messages.create(
            model=MOCK_MODEL, max_tokens=16000, system=SYSTEM, tools=tools, messages=messages
        )
        print(f"[model] stop_reason={response.stop_reason}")

        # 1. Always append the assistant turn exactly as returned (all blocks, in order).
        messages.append({"role": "assistant", "content": response.content})

        # 2. Normal termination: the model decided it is done.
        if response.stop_reason == "end_turn":
            return "".join(b.text for b in response.content if b.type == "text")

        # 3. The model asked for tools: execute every tool_use block.
        if response.stop_reason == "tool_use":
            results = []
            for block in response.content:
                if block.type != "tool_use":
                    continue
                print(f"[tool ] {block.name}({json.dumps(block.input)})")
                output = IMPLEMENTATIONS[block.name](**block.input)
                results.append({"type": "tool_result", "tool_use_id": block.id, "content": json.dumps(output)})
            # 4. Return all results in ONE user message, so the model can reason about them next.
            messages.append({"role": "user", "content": results})
            continue

        # Any other stop_reason is outside this minimal example (see examples 3 and 4).
        raise RuntimeError(f"Unhandled stop_reason: {response.stop_reason}")


def main(argv: list[str]) -> None:
    client = make_client(SCRIPT, live="--live" in argv)
    answer = run_agent(client, "Hi! Where is my order BR-1042?")
    print(f"[final] {answer}")


if __name__ == "__main__":
    main(sys.argv[1:])
