"""Enforcement and handoff patterns for a multi-step support workflow (mock mode).

  * `Workflow` runs a Messages-API-style loop over scripted model turns (TS 1.1 mock client)
    and executes tools through `execute()`, where PROGRAMMATIC PREREQUISITES are enforced:
    `process_refund` refuses to run unless this session has already verified the customer through `get_customer` and
    `lookup_order` has returned an order owned by that customer, and it is blocked when the
    amount exceeds the order total or the policy limit an agent may approve (the case must
    be escalated to a human). A blocked call returns a structured `is_error` result naming
    what is missing; it is never executed.
  * `enforce=False` gives the prompt-only variant: the same rule lives only in the system
    prompt. The scripted model that skips verification shows the failure mode a prompt
    cannot rule out (prompt compliance is probabilistic; this script is one such run, not
    a measurement of a rate).
  * `HandoffSummary` is the structured escalation record a human agent receives instead of
    the transcript.
"""
from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Optional

from ..ts_1_1.mock_client import MOCK_MODEL, MockAnthropic, Turn

DATA = json.loads((Path(__file__).parent / "data" / "support.json").read_text(encoding="utf-8"))
SYSTEM = ("You are a support agent. Always verify the customer with get_customer and confirm the "
          "order belongs to them with lookup_order before calling process_refund.")


# --- Tools (synthetic) ----------------------------------------------------------------------------
def get_customer(email: str) -> dict:
    c = DATA["customers"].get(email)
    return {"found": False} if c is None else {"found": True, **c}


def lookup_order(order_id: str) -> dict:
    o = DATA["orders"].get(order_id)
    return {"found": False} if o is None else {"found": True, "order_id": order_id, **o}


def process_refund(order_id: str, amount: float) -> dict:
    return {"refunded": True, "order_id": order_id, "amount": amount}


TOOLS = {"get_customer": get_customer, "lookup_order": lookup_order, "process_refund": process_refund}


# --- Programmatic prerequisites -----------------------------------------------------------------------
@dataclass
class State:
    """What the application (not the model) knows has actually happened in this session."""
    verified_customer_id: Optional[str] = None
    orders_seen: dict = field(default_factory=dict)   # order_id -> {"owner": customer_id, "total": amount}
    executed: list = field(default_factory=list)      # tool names actually executed


def missing_prerequisites(name: str, args: dict, state: State) -> list[str]:
    if name != "process_refund":
        return []
    missing = []
    if state.verified_customer_id is None:
        missing.append("get_customer must return a verified customer first")
    order = state.orders_seen.get(args.get("order_id"))
    if order is None:
        missing.append("lookup_order must return this order first")
    else:
        if state.verified_customer_id and order["owner"] != state.verified_customer_id:
            missing.append("the order does not belong to the verified customer")
        if args.get("amount", 0) > order["total"]:
            missing.append("the amount exceeds the order total")
    limit = DATA["policy"]["refund_limit_without_human"]
    if args.get("amount", 0) > limit:
        missing.append(f"refunds above {limit:.0f} need a human: escalate with a handoff summary")
    return missing


def record(name: str, result: dict, state: State) -> None:
    state.executed.append(name)
    if name == "get_customer" and result.get("found") and result.get("verified"):
        state.verified_customer_id = result["customer_id"]
    if name == "lookup_order" and result.get("found"):
        state.orders_seen[result["order_id"]] = {"owner": result["customer_id"], "total": result["total"]}


def execute(name: str, args: dict, state: State, enforce: bool) -> tuple[dict, bool]:
    """Run one tool call. Returns (content, is_error). Blocked calls are never executed."""
    if enforce:
        missing = missing_prerequisites(name, args, state)
        if missing:
            return {"blocked": name, "missing_prerequisites": missing,
                    "next_step": "complete the prerequisites, then retry"}, True
    result = TOOLS[name](**args)
    record(name, result, state)
    return result, False


@dataclass
class Workflow:
    enforce: bool = True
    max_turns: int = 10
    state: State = field(default_factory=State)
    trace: list = field(default_factory=list)

    def run(self, request: str, script: list[Turn]) -> dict:
        client = MockAnthropic(script)
        messages: list[dict] = [{"role": "user", "content": request}]
        for _ in range(self.max_turns):        # safeguard; normal end is end_turn
            r = client.messages.create(model=MOCK_MODEL, max_tokens=4000, system=SYSTEM,
                                       tools=[{"name": n, "input_schema": {"type": "object"}} for n in TOOLS],
                                       messages=messages)
            messages.append({"role": "assistant", "content": r.content})
            if r.stop_reason == "end_turn":
                return {"status": "completed", "answer": "".join(b.text for b in r.content if b.type == "text"),
                        "executed": self.state.executed, "trace": self.trace}
            if r.stop_reason != "tool_use":
                return {"status": "needs_human", "stop_reason": r.stop_reason, "trace": self.trace}
            results = []
            for b in r.content:
                if b.type != "tool_use":
                    continue
                content, is_error = execute(b.name, b.input, self.state, self.enforce)
                self.trace.append({"tool": b.name, "status": "blocked" if is_error else "ok"})
                results.append({"type": "tool_result", "tool_use_id": b.id, "content": json.dumps(content),
                                **({"is_error": True} if is_error else {})})
            messages.append({"role": "user", "content": results})
        return {"status": "needs_human", "reason": "turn limit", "trace": self.trace}


# --- Multi-concern requests ------------------------------------------------------------------------------
def investigate(concern: dict, shared: dict) -> dict:
    """One concern, investigated with the shared context (customer record fetched once)."""
    kind, order = concern["kind"], DATA["orders"].get(concern.get("order_id", ""), {})
    if "order_id" in concern and order.get("customer_id") != shared["customer"]["customer_id"]:
        return {"concern": kind, "order_id": concern["order_id"], "finding": "order not owned by this customer",
                "action": "ask the customer to confirm the order number"}
    if kind == "damaged item":
        limit = DATA["policy"]["refund_limit_without_human"]
        if not order.get("damaged"):
            action = "no refund: the order is not recorded as damaged"
        else:
            action = "refund" if order.get("total", 0) <= limit else "escalate: above refund limit"
        return {"concern": kind, "order_id": concern["order_id"], "finding": f"damaged={order.get('damaged')}", "action": action}
    if kind == "address change":
        return {"concern": kind, "finding": f"current address: {shared['customer']['address']}", "action": "update address"}
    if kind == "missing points":
        return {"concern": kind, "order_id": concern["order_id"], "finding": f"points_awarded={order.get('points_awarded')}",
                "action": "award points" if not order.get("points_awarded") else "no action: points already awarded"}
    return {"concern": kind, "finding": "unknown concern", "action": "ask the customer"}


def resolve_multi_concern(email: str, concerns: list[dict]) -> dict:
    shared = {"customer": get_customer(email)}                     # fetched ONCE, shared by every item
    if not (shared["customer"].get("found") and shared["customer"].get("verified")):
        return {"customer_id": None, "items": [], "resolution": "verify the customer before investigating"}
    with ThreadPoolExecutor(max_workers=max(1, len(concerns))) as pool:   # independent items in parallel
        items = list(pool.map(lambda c: investigate(c, shared), concerns))
    return {"customer_id": shared["customer"]["customer_id"], "items": items,
            "resolution": "; ".join(f"{i['concern']}: {i['action']}" for i in items)}


# --- Structured handoff -------------------------------------------------------------------------------------
@dataclass
class HandoffSummary:
    customer_id: str
    issue: str
    root_cause: str
    actions_taken: list[str]
    refund_amount: Optional[float]
    recommended_action: str
    open_questions: list[str] = field(default_factory=list)

    REQUIRED = ("customer_id", "issue", "root_cause", "recommended_action")

    def problems(self) -> list[str]:
        out = [f"missing {k}" for k in self.REQUIRED if not getattr(self, k)]
        if "refund" in self.issue.lower() and self.refund_amount is None:
            out.append("missing refund_amount")                    # required whenever money is involved
        return out

    def to_json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False)


def compile_handoff(customer_id: str, item: dict, order: dict, executed: list[str]) -> HandoffSummary:
    """Build the handoff from what the workflow actually found and did (not from memory)."""
    return HandoffSummary(
        customer_id=customer_id,
        issue=f"{item['order_id']} {item['concern']}; customer requests a refund",
        root_cause=f"lookup_order shows {item['finding']} for {item['order_id']}",
        actions_taken=[f"ran {name}" for name in executed],
        refund_amount=order["total"],
        recommended_action=(f"approve or decline a refund of {order['total']:.2f} "
                            f"(above the {DATA['policy']['refund_limit_without_human']:.0f} agent limit)"),
        open_questions=["does the customer prefer a replacement?"])
