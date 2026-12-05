"""A teaching model of Agent SDK hooks (NOT the SDK), runnable offline.

Shapes mirror the documented SDK (discrepancy X-13):
  * hooks are registered per event as matchers: {"PreToolUse": [HookMatcher(matcher, hooks)]};
    a matcher made only of letters, digits, "_", "-", spaces, "," and "|" is an exact name or
    a list of exact names; anything else is an unanchored regex (MCP tools are named
    mcp__<server>__<action>);
  * a callback receives (input_data, tool_use_id, context) and returns a dict;
  * PreToolUse may return hookSpecificOutput.permissionDecision = "allow" | "deny" | "ask" |
    "defer" with a permissionDecisionReason (shown to the model on deny) and updatedInput;
    when several hooks decide, deny > defer > ask > allow. In the SDK matching hooks run in
    parallel; this model runs them in order and stops at the first deny (a simplification
    that yields the same winner);
  * PostToolUse receives tool_input and tool_response and may return
    hookSpecificOutput.updatedToolOutput (replaces what the model sees) or additionalContext.
  * If a callback raises, the call goes ahead by default (fail open); on_failure="block"
    makes that matcher fail closed. This is why "deterministic" depends on the hook itself
    being correct and fast.
"""
from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Optional

from ..ts_1_1.mock_client import MOCK_MODEL, MockAnthropic, Turn

DATA = json.loads((Path(__file__).parent / "data" / "mcp_records.json").read_text(encoding="utf-8"))
REFUND_LIMIT = 500.0
PLAIN = re.compile(r"^[A-Za-z0-9_\- ,|]*$")


@dataclass
class HookMatcher:
    matcher: Optional[str]
    hooks: list[Callable]
    on_failure: str = "continue"          # "continue" (fail open, the default) or "block"

    def matches(self, tool_name: str) -> bool:
        m = self.matcher
        if m in (None, "", "*"):
            return True
        if PLAIN.match(m):                # exact names, separated by "|" or ","
            return tool_name in {p.strip() for p in re.split(r"[|,]", m)}
        return re.search(m, tool_name) is not None   # otherwise: unanchored regular expression


# --- Tools (synthetic MCP tools + a local one) ----------------------------------------------
def get_order(order_id: str) -> dict:
    return dict(DATA["orders_server"])


def get_shipment(order_id: str) -> dict:
    return dict(DATA["shipping_server"])


def process_refund(order_id: str, amount: float) -> dict:
    return {"refunded": True, "order_id": order_id, "amount": amount}


def escalate_to_human(summary: str) -> dict:
    return {"escalated": True, "ticket": "HUM-301"}


TOOLS = {"mcp__orders__get_order": get_order, "mcp__shipping__get_shipment": get_shipment,
         "mcp__payments__process_refund": process_refund, "escalate_to_human": escalate_to_human}


# --- Runtime -----------------------------------------------------------------------------------
@dataclass
class Agent:
    hooks: dict = field(default_factory=dict)
    trace: list = field(default_factory=list)
    executed: list = field(default_factory=list)
    seen_by_model: list = field(default_factory=list)

    def _run_hooks(self, event: str, payload: dict, tool_use_id: str) -> tuple[dict, Optional[str]]:
        """Merge the outputs of every matching callback; return (merged, failure_reason)."""
        merged: dict = {}
        for m in self.hooks.get(event, []):
            if not m.matches(payload["tool_name"]):
                continue
            for cb in m.hooks:
                try:
                    out = cb({"hook_event_name": event, **payload}, tool_use_id, None) or {}
                except Exception as e:                       # noqa: BLE001 — modelled behaviour
                    self.trace.append({"event": event, "hook_error": str(e), "on_failure": m.on_failure})
                    if m.on_failure == "block":
                        return {}, f"hook failed and is configured to block: {e}"
                    continue                                 # fail open: the call goes ahead
                spec = out.get("hookSpecificOutput", {})
                if spec.get("permissionDecision") == "deny":   # deny takes priority
                    return {"hookSpecificOutput": spec}, None
                merged.setdefault("hookSpecificOutput", {}).update(spec)
        return merged, None

    def call_tool(self, name: str, args: dict, tool_use_id: str) -> tuple[dict, bool]:
        pre, failure = self._run_hooks("PreToolUse", {"tool_name": name, "tool_input": args}, tool_use_id)
        spec = pre.get("hookSpecificOutput", {})
        if failure:
            self.trace.append({"tool": name, "status": "blocked (hook failure)"})
            return {"error": failure}, True
        if spec.get("permissionDecision") == "deny":
            self.trace.append({"tool": name, "status": "denied by hook"})
            return {"error": spec.get("permissionDecisionReason", "denied")}, True
        args = spec.get("updatedInput", args)
        response = TOOLS[name](**args)
        self.executed.append(name)
        post, _ = self._run_hooks("PostToolUse", {"tool_name": name, "tool_input": args, "tool_response": response}, tool_use_id)
        pspec = post.get("hookSpecificOutput", {})
        shown = pspec.get("updatedToolOutput", response)
        if "additionalContext" in pspec:
            shown = {"result": shown, "context": pspec["additionalContext"]}
        self.trace.append({"tool": name, "status": "ok", "transformed": shown is not response})
        self.seen_by_model.append(shown)
        return shown, False

    def run(self, request: str, script: list[Turn], max_turns: int = 10) -> dict:
        client = MockAnthropic(script)
        messages: list[dict] = [{"role": "user", "content": request}]
        for _ in range(max_turns):
            r = client.messages.create(model=MOCK_MODEL, max_tokens=4000, messages=messages,
                                       tools=[{"name": n, "input_schema": {"type": "object"}} for n in TOOLS])
            messages.append({"role": "assistant", "content": r.content})
            if r.stop_reason == "end_turn":
                return {"status": "completed", "answer": "".join(b.text for b in r.content if b.type == "text")}
            if r.stop_reason != "tool_use":
                return {"status": "needs_human", "stop_reason": r.stop_reason}
            results = []
            for b in r.content:
                if b.type == "tool_use":
                    content, is_error = self.call_tool(b.name, b.input, b.id)
                    results.append({"type": "tool_result", "tool_use_id": b.id, "content": json.dumps(content),
                                    **({"is_error": True} if is_error else {})})
            messages.append({"role": "user", "content": results})
        return {"status": "needs_human", "reason": "turn limit"}


# --- Hook callbacks used by the examples --------------------------------------------------------
def to_iso(value: Any) -> Any:
    """Unix seconds or ISO 8601 with offset -> ISO 8601 in UTC."""
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(value, tz=timezone.utc).isoformat()
    if isinstance(value, str) and "T" in value:
        return datetime.fromisoformat(value).astimezone(timezone.utc).isoformat()
    return value


def normalise_mcp_output(input_data: dict, tool_use_id: Optional[str], context: Any) -> dict:
    """PostToolUse: one shape for every source — UTC ISO timestamps and named statuses."""
    r = dict(input_data["tool_response"])
    for key in ("created", "shipped_at"):
        if key in r:
            r[key] = to_iso(r[key])
    if isinstance(r.get("status"), int):
        r["status"] = DATA["status_codes"].get(str(r["status"]), f"unknown({r['status']})")
    if "state" in r:
        r["status"] = r.pop("state").lower()
    if "total_cents" in r:
        r["total"] = r.pop("total_cents") / 100
    return {"hookSpecificOutput": {"hookEventName": "PostToolUse", "updatedToolOutput": r}}


def _deny(reason: str) -> dict:
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                   "permissionDecisionReason": reason}}


def block_large_refunds(input_data: dict, tool_use_id: Optional[str], context: Any) -> dict:
    """PreToolUse: deny refunds above the limit and redirect to the escalation workflow.

    Fails closed on bad input: a missing, renamed or non-numeric amount is denied, never
    treated as 0 (that would silently let the call through).
    """
    amount = input_data["tool_input"].get("amount")
    if isinstance(amount, bool) or not isinstance(amount, (int, float)) or not math.isfinite(amount) or amount <= 0:
        return _deny("Refund request has no valid positive amount; ask for the amount or escalate_to_human.")
    if amount > REFUND_LIMIT:
        return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                "permissionDecisionReason": (f"Refunds above {REFUND_LIMIT:.0f} need a human. Call escalate_to_human "
                                             "with customer, order, amount and reason.")}}
    return {}                                                 # no decision: the normal flow applies
