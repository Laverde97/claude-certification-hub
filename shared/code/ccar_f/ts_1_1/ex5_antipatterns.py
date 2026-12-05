"""Example 5 — three common anti-patterns vs. the correct loop, on the same scripted run.

Run: python3 -m ccar_f.ts_1_1.ex5_antipatterns

The scenario needs three tool calls before the final answer. The model's turns contain
ordinary things real models produce: a preamble before a tool call, and the word "Done"
in the middle of a task. Each wrong loop fails differently:

  A. text_sniffing      - stops when the assistant text contains "done"/"finished"
  B. text_means_final   - stops as soon as a response contains any text block
  C. cap_as_stop_rule   - runs a fixed number of iterations and returns whatever it has
  D. correct            - continues on "tool_use", stops on "end_turn"
"""
from __future__ import annotations

import json
import re
import sys

from .mock_client import MOCK_MODEL, TextBlock, ToolUseBlock, Turn, make_client
from .tools import IMPLEMENTATIONS, definitions

TOOLS = definitions("get_order_status", "get_shipment")
QUESTION = "Where is my tent order BR-1042, and has BR-1043 shipped?"
FINAL = ("Your tent (BR-1042) is in transit with Rapid Parcel, ETA 2026-11-28. "
         "BR-1043 (headlamp) has not shipped yet; it is still being processed.")


def script() -> list[Turn]:
    return [
        Turn([TextBlock("Let me check your orders."),
              ToolUseBlock("toolu_51", "get_order_status", {"order_id": "BR-1042"})], "tool_use"),
        Turn([TextBlock("Done with the first lookup; now I'll track the parcel."),
              ToolUseBlock("toolu_52", "get_shipment", {"shipment_id": "SH-5501"})], "tool_use"),
        Turn([ToolUseBlock("toolu_53", "get_order_status", {"order_id": "BR-1043"})], "tool_use"),
        Turn([TextBlock(FINAL)], "end_turn"),
    ]


def _call(client, messages):
    return client.messages.create(model=MOCK_MODEL, max_tokens=16000, tools=TOOLS, messages=messages)


def _text(response) -> str:
    return "".join(b.text for b in response.content if b.type == "text")


def _tool_results(response) -> list[dict]:
    return [{"type": "tool_result", "tool_use_id": b.id,
             "content": json.dumps(IMPLEMENTATIONS[b.name](**b.input))}
            for b in response.content if b.type == "tool_use"]


# --- Anti-pattern A: parse natural language to decide termination -------------------------
def text_sniffing(client) -> str:
    messages = [{"role": "user", "content": QUESTION}]
    while True:
        r = _call(client, messages)
        messages.append({"role": "assistant", "content": r.content})
        if re.search(r"\b(done|finished|complete)\b", _text(r), re.I):   # WRONG
            return _text(r)
        messages.append({"role": "user", "content": _tool_results(r)})


# --- Anti-pattern B: "the response has text, so it must be the answer" --------------------
def text_means_final(client) -> str:
    messages = [{"role": "user", "content": QUESTION}]
    while True:
        r = _call(client, messages)
        messages.append({"role": "assistant", "content": r.content})
        if _text(r):                                                      # WRONG
            return _text(r)
        messages.append({"role": "user", "content": _tool_results(r)})


# --- Anti-pattern C: an arbitrary iteration cap as the primary stopping mechanism -----------
def cap_as_stop_rule(client, iterations: int = 2) -> str:
    messages = [{"role": "user", "content": QUESTION}]
    r = None
    for _ in range(iterations):                                           # WRONG as the stop rule
        r = _call(client, messages)
        messages.append({"role": "assistant", "content": r.content})
        if r.stop_reason == "tool_use":
            messages.append({"role": "user", "content": _tool_results(r)})
    return _text(r)  # silently returns a partial "answer"


# --- D: the correct loop ------------------------------------------------------------------
def correct(client) -> str:
    messages = [{"role": "user", "content": QUESTION}]
    while True:
        r = _call(client, messages)
        messages.append({"role": "assistant", "content": r.content})
        if r.stop_reason == "end_turn":
            return _text(r)
        if r.stop_reason == "tool_use":
            messages.append({"role": "user", "content": _tool_results(r)})
            continue
        raise RuntimeError(f"Unhandled stop_reason {r.stop_reason}")


LOOPS = {"A text_sniffing": text_sniffing, "B text_means_final": text_means_final,
         "C cap_as_stop_rule": cap_as_stop_rule, "D correct": correct}


def compare() -> list[dict]:
    rows = []
    for name, loop in LOOPS.items():
        client = make_client(script())
        answer = loop(client)
        rows.append({"loop": name, "model_calls": client.turns_used, "answer": answer,
                     "correct": answer == FINAL})
    return rows


def main(argv: list[str]) -> None:
    if "--live" in argv:
        print("Example 5 is a scripted comparison; it has no live mode.")
        return
    for row in compare():
        verdict = "OK " if row["correct"] else "BAD"
        print(f"[{verdict}] {row['loop']:<20} calls={row['model_calls']}  returned: {row['answer']!r}")


if __name__ == "__main__":
    main(sys.argv[1:])
