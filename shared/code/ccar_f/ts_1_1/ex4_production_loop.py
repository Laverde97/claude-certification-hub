"""Example 4 — a production-shaped agent loop.

Run: python3 -m ccar_f.ts_1_1.ex4_production_loop

Two different ideas must not be confused:

  * NORMAL TERMINATION is decided by the model: stop_reason == "end_turn".
  * OPERATIONAL SAFEGUARDS (call budget, token budget, wall-clock limit, per-tool timeout)
    protect cost, latency and users when something goes wrong. When a safeguard trips, the
    run is NOT "done": it ends with an explicit status (here "needs_human") so a person or
    another system can take over. A safeguard is a circuit breaker, not the stopping rule.

Other production concerns shown: injected client and clock (testable), tool registry with
schemas next to implementations, concurrent execution of parallel tool calls with a
timeout, structured trace events, and a result object instead of a bare string.
"""
from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeout
from dataclasses import dataclass, field
from typing import Any, Callable, Optional

from .mock_client import MOCK_MODEL, TextBlock, ToolUseBlock, Turn, make_client
from .tools import IMPLEMENTATIONS, TOOL_DEFINITIONS, ToolError


@dataclass(frozen=True)
class LoopBudget:
    """Safety limits. Generous enough that a healthy run never reaches them."""
    max_model_calls: int = 25
    max_input_tokens: int = 400_000      # history is resent every call, so input grows fastest
    max_output_tokens: int = 60_000
    max_seconds: float = 300.0           # checked between calls; also set the SDK's request timeout
                                         # (e.g. client.with_options(timeout=...)) to bound one call
    tool_timeout_seconds: float = 10.0   # real time (threads), not the injected clock
    max_errors_per_tool: int = 3         # docs: limit how many retries the loop allows


@dataclass
class LoopResult:
    status: str                  # completed | needs_human | refused | context_exhausted
    text: Optional[str]
    reason: str
    model_calls: int
    output_tokens: int
    input_tokens: int = 0
    messages: list[dict] = field(repr=False, default_factory=list)
    trace: list[dict] = field(repr=False, default_factory=list)


@dataclass
class Tool:
    definition: dict
    run: Callable[..., Any]


class AgentLoop:
    def __init__(self, client, *, system: str, tools: dict[str, Tool], budget: LoopBudget = LoopBudget(),
                 model: str = MOCK_MODEL, max_tokens: int = 16000,
                 clock: Callable[[], float] = time.monotonic,
                 on_event: Optional[Callable[[dict], None]] = None):
        self.client, self.system, self.tools, self.budget = client, system, tools, budget
        self.model, self.max_tokens, self.clock = model, max_tokens, clock
        self.on_event = on_event or (lambda e: None)

    # -- helpers ---------------------------------------------------------------------------
    def _emit(self, trace: list[dict], **event: Any) -> None:
        trace.append(event)
        self.on_event(event)

    def _run_tool(self, block) -> dict:
        base = {"type": "tool_result", "tool_use_id": block.id}
        tool = self.tools.get(block.name)
        if tool is None:
            return {**base, "is_error": True, "content": f"Unknown tool {block.name!r}."}
        try:
            return {**base, "content": json.dumps(tool.run(**block.input))}
        except ToolError as exc:
            return {**base, "is_error": True, "content": str(exc)}
        except Exception as exc:  # never let one tool crash the run
            return {**base, "is_error": True, "content": f"Tool failed ({type(exc).__name__})."}

    def _run_tools(self, blocks: list) -> list[dict]:
        """Execute parallel tool calls concurrently under ONE shared deadline.

        Results keep the order of the calls. A call still running at the deadline gets an
        is_error result, and the loop does not wait for it: the executor is shut down with
        wait=False, so a hung dependency cannot block the run. (Python threads cannot be
        killed; the abandoned thread finishes in the background. Tools with side effects
        should therefore enforce their own timeouts and be idempotent.)
        """
        pool = ThreadPoolExecutor(max_workers=max(1, len(blocks)))
        deadline = time.monotonic() + self.budget.tool_timeout_seconds
        try:
            futures = [(b, pool.submit(self._run_tool, b)) for b in blocks]
            results = []
            for block, fut in futures:
                try:
                    results.append(fut.result(timeout=max(0.0, deadline - time.monotonic())))
                except FutureTimeout:
                    results.append({"type": "tool_result", "tool_use_id": block.id, "is_error": True,
                                    "content": f"Tool {block.name} exceeded {self.budget.tool_timeout_seconds}s."})
            return results
        finally:
            pool.shutdown(wait=False, cancel_futures=True)

    def _safeguard_tripped(self, calls: int, in_tokens: int, out_tokens: int, started: float) -> Optional[str]:
        b = self.budget
        if calls >= b.max_model_calls:
            return f"model-call budget reached ({calls}/{b.max_model_calls})"
        if in_tokens >= b.max_input_tokens:
            return f"input-token budget reached ({in_tokens}/{b.max_input_tokens})"
        if out_tokens >= b.max_output_tokens:
            return f"output-token budget reached ({out_tokens}/{b.max_output_tokens})"
        if self.clock() - started >= b.max_seconds:
            return f"wall-clock limit reached ({b.max_seconds:.0f}s)"
        return None

    # -- the loop --------------------------------------------------------------------------
    def run(self, user_message: str) -> LoopResult:
        messages: list[dict] = [{"role": "user", "content": user_message}]
        trace: list[dict] = []
        calls = in_tokens = out_tokens = 0
        tool_errors: dict[str, int] = {}
        started = self.clock()
        definitions = [t.definition for t in self.tools.values()]

        def result(status: str, text: Optional[str], reason: str) -> LoopResult:
            self._emit(trace, event="finish", status=status, reason=reason)
            return LoopResult(status, text, reason, calls, out_tokens, in_tokens, messages, trace)

        while True:
            # Safeguards are checked BEFORE spending more; they never replace end_turn.
            tripped = self._safeguard_tripped(calls, in_tokens, out_tokens, started)
            if tripped:
                return result("needs_human", None, tripped)

            response = self.client.messages.create(model=self.model, max_tokens=self.max_tokens,
                                                   system=self.system, tools=definitions, messages=messages)
            calls += 1
            in_tokens += response.usage.input_tokens
            out_tokens += response.usage.output_tokens
            self._emit(trace, event="model", n=calls, stop_reason=response.stop_reason,
                       input_tokens=response.usage.input_tokens, output_tokens=response.usage.output_tokens)

            if response.stop_reason == "max_tokens":
                # Policy for this service: escalate instead of retrying (see example 3 for retry).
                # Keep the evidence for the human: record the truncated blocks in the trace.
                self._emit(trace, event="truncated", blocks=[b.type for b in response.content])
                return result("needs_human", None, "response truncated by max_tokens")

            messages.append({"role": "assistant", "content": response.content})

            if response.stop_reason == "end_turn":
                text = "".join(b.text for b in response.content if b.type == "text")
                return result("completed", text, "end_turn")
            if response.stop_reason == "tool_use":
                blocks = [b for b in response.content if b.type == "tool_use"]
                results = self._run_tools(blocks)
                for blk, res in zip(blocks, results):
                    failed = bool(res.get("is_error"))
                    tool_errors[blk.name] = tool_errors.get(blk.name, 0) + 1 if failed else 0
                    self._emit(trace, event="tool", name=blk.name, tool_use_id=blk.id, is_error=failed)
                messages.append({"role": "user", "content": results})
                failing = [n for n, k in tool_errors.items() if k >= self.budget.max_errors_per_tool]
                if failing:  # the model keeps retrying a broken tool: stop paying and escalate
                    return result("needs_human", None,
                                  f"tool {failing[0]} failed {tool_errors[failing[0]]} times in a row")
                continue
            if response.stop_reason == "pause_turn":
                continue
            if response.stop_reason == "refusal":
                return result("refused", None, "model declined the request")
            if response.stop_reason == "model_context_window_exceeded":
                return result("context_exhausted", None, "conversation no longer fits the context window")
            return result("needs_human", None, f"unexpected stop_reason {response.stop_reason!r}")


# --- Demo ----------------------------------------------------------------------------------
def support_tools() -> dict[str, Tool]:
    names = ("get_order_status", "get_shipment")
    return {n: Tool(TOOL_DEFINITIONS[n], IMPLEMENTATIONS[n]) for n in names}


HEALTHY = [
    Turn([ToolUseBlock("toolu_31", "get_order_status", {"order_id": "BR-1042"})], "tool_use", output_tokens=60),
    Turn([ToolUseBlock("toolu_32", "get_shipment", {"shipment_id": "SH-5501"})], "tool_use", output_tokens=55),
    Turn([TextBlock("BR-1042 is in transit with Rapid Parcel and should arrive on 2026-11-28.")],
         "end_turn", output_tokens=40),
]

# A malfunctioning run: the model keeps re-checking the same order and never finishes.
RUNAWAY = [Turn([ToolUseBlock(f"toolu_4{i}", "get_order_status", {"order_id": "BR-1042"})], "tool_use")
           for i in range(10)]


class FakeClock:
    """Deterministic clock for reproducible demos and tests (each reading advances 1 s)."""

    def __init__(self):
        self.t = 0.0

    def __call__(self) -> float:
        self.t += 1.0
        return self.t


def main(argv: list[str]) -> None:
    live = "--live" in argv
    print("== healthy run")
    loop = AgentLoop(make_client(HEALTHY, live), system="You are Brisa Outdoor Co. support.",
                     tools=support_tools(), clock=FakeClock(),
                     on_event=lambda e: print(f"[event] {json.dumps(e)}"))
    r = loop.run("Where is BR-1042?")
    print(f"[result] status={r.status} reason={r.reason} calls={r.model_calls} "
          f"input_tokens={r.input_tokens} output_tokens={r.output_tokens}")
    print(f"[answer] {r.text}")

    if live:
        return  # the runaway scenario only makes sense with the scripted mock
    print("== runaway run (safeguard: 4 model calls)")
    loop = AgentLoop(make_client(RUNAWAY), system="You are Brisa Outdoor Co. support.",
                     tools=support_tools(), budget=LoopBudget(max_model_calls=4), clock=FakeClock())
    r = loop.run("Where is BR-1042?")
    print(f"[result] status={r.status} reason={r.reason} calls={r.model_calls}")
    print(f"[handoff] transcript kept for the human agent: {len(r.messages)} messages")


if __name__ == "__main__":
    main(sys.argv[1:])
