"""Example 3 — errors inside the loop and every stop_reason handled explicitly.

Run: python3 -m ccar_f.ts_1_1.ex3_error_handling

Principles demonstrated:
  * A failing tool is NOT a failing loop. Return a tool_result with "is_error": True and a
    useful message; the model then decides how to recover (retry, try another tool, ask).
  * Every tool_use gets a tool_result, even when the tool failed or does not exist.
  * stop_reason values other than tool_use/end_turn are handled on purpose:
      max_tokens  -> output was cut off. If the last block is a tool_use, its input may be
                     incomplete: never execute it; retry with more room (documented remedy).
                     If it is text, return it marked as truncated (or ask the model to continue).
      refusal     -> the model declined; do not resend the same request unchanged: surface it,
                     or apply your fallback policy (the docs suggest reading stop_details and
                     retrying on a fallback model)
      pause_turn  -> (server tools only) re-send to let the server continue
      model_context_window_exceeded -> generation hit the model's context window; the
                     response is valid but truncated: stop, then reduce or summarise context
"""
from __future__ import annotations

import json
import sys

from .mock_client import MOCK_MODEL, TextBlock, ToolUseBlock, Turn, make_client
from .tools import IMPLEMENTATIONS, ToolError, definitions

SYSTEM = "You are the support assistant of Brisa Outdoor Co. If a tool fails, decide how to recover."
TOOLS = definitions("get_order_status", "get_shipment")


def _expect_one_error(results: list[dict]) -> None:
    assert [r.get("is_error", False) for r in results] == [False, True]


def _expect_timeout(results: list[dict]) -> None:
    assert results[0]["is_error"] and "timed out" in results[0]["content"]


SCRIPT = [
    Turn([ToolUseBlock("toolu_21", "get_order_status", {"order_id": "BR-1042"}),
          ToolUseBlock("toolu_22", "get_order_status", {"order_id": "BR-9999"})], "tool_use"),
    # This call needs more output room than the initial max_tokens: the mock first returns
    # stop_reason "max_tokens" with an INCOMPLETE tool_use block, which must not be executed.
    Turn([ToolUseBlock("toolu_23", "get_shipment", {"shipment_id": "SH-5501"})], "tool_use",
         expect=_expect_one_error, needs_max_tokens=2048),
    # The model sees the timeout and decides to retry once.
    Turn([ToolUseBlock("toolu_24", "get_shipment", {"shipment_id": "SH-5501"})], "tool_use",
         expect=_expect_timeout),
    Turn([TextBlock("BR-1042 is in transit with Rapid Parcel (ETA 2026-11-28). I could not find an order "
                    "BR-9999; please check the number on your confirmation email.")], "end_turn"),
]


class Flaky:
    """Wraps a tool so its first call raises a transient error (simulated network timeout)."""

    def __init__(self, fn):
        self.fn, self.calls = fn, 0

    def __call__(self, **kwargs):
        self.calls += 1
        if self.calls == 1:
            raise TimeoutError("shipment service timed out after 5 s")
        return self.fn(**kwargs)


def make_registry() -> dict:
    """Fresh tool registry per run (the flaky wrapper keeps per-run state)."""
    return {**IMPLEMENTATIONS, "get_shipment": Flaky(IMPLEMENTATIONS["get_shipment"])}


def execute(block, registry: dict) -> dict:
    """Never raises: every outcome becomes a tool_result the model can reason about."""
    base = {"type": "tool_result", "tool_use_id": block.id}
    fn = registry.get(block.name)
    if fn is None:
        return {**base, "is_error": True, "content": f"Unknown tool {block.name!r}."}
    try:
        return {**base, "content": json.dumps(fn(**block.input))}
    except ToolError as exc:          # expected business/validation failure
        return {**base, "is_error": True, "content": str(exc)}
    except TimeoutError as exc:       # transient: say so, so the model may retry
        return {**base, "is_error": True, "content": f"{exc}. This error is transient; retrying may work."}
    except Exception as exc:          # unexpected bug: report without leaking internals
        return {**base, "is_error": True, "content": f"Tool failed unexpectedly ({type(exc).__name__})."}


# max_tokens starts low only so the mock can demonstrate truncation. In --live mode use a
# realistic value (e.g. 16000): on models that think by default, thinking uses the output budget.
def run_agent(client, user_message: str, max_tokens: int = 1024, max_tokens_ceiling: int = 8192,
              registry: dict | None = None) -> dict:
    registry = registry if registry is not None else make_registry()
    messages = [{"role": "user", "content": user_message}]
    while True:
        response = client.messages.create(model=MOCK_MODEL, max_tokens=max_tokens, system=SYSTEM,
                                          tools=TOOLS, messages=messages)
        reason = response.stop_reason
        print(f"[model] stop_reason={reason}")

        if reason == "max_tokens":
            last = response.content[-1] if response.content else None
            if last is not None and last.type == "tool_use":
                # The tool input may be incomplete: never execute it. Do not append the
                # truncated turn; retry the same request with more room, up to a ceiling.
                if max_tokens >= max_tokens_ceiling:
                    return {"status": "truncated", "text": None}
                max_tokens *= 2
                print(f"[loop ] truncated tool_use: retrying the same request with max_tokens={max_tokens}")
                continue
            # Truncated text: return what exists, clearly marked (a caller could also ask to continue).
            return {"status": "truncated", "text": "".join(b.text for b in response.content if b.type == "text")}

        messages.append({"role": "assistant", "content": response.content})

        if reason == "end_turn":
            return {"status": "completed", "text": "".join(b.text for b in response.content if b.type == "text")}
        if reason == "tool_use":
            results = [execute(b, registry) for b in response.content if b.type == "tool_use"]
            for r in results:
                flag = "ERROR" if r.get("is_error") else "ok"
                print(f"[tool ] {r['tool_use_id']} -> {flag}: {r['content'][:70]}")
            messages.append({"role": "user", "content": results})
            continue
        if reason == "pause_turn":
            # server-tool loop paused: re-send the history (paused turn already appended).
            # A production loop bounds this with a budget (see example 4).
            continue
        if reason == "refusal":
            return {"status": "refused", "text": None}
        if reason == "model_context_window_exceeded":
            return {"status": "context_exhausted", "text": None}
        raise RuntimeError(f"Unexpected stop_reason: {reason}")  # e.g. stop_sequence if you set one


def main(argv: list[str]) -> None:
    client = make_client(SCRIPT, live="--live" in argv)
    result = run_agent(client, "Can you track BR-1042? Also, is BR-9999 one of my orders?")
    print(f"[final] status={result['status']} text={result['text']}")


if __name__ == "__main__":
    main(sys.argv[1:])
