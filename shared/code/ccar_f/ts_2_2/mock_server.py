"""A mock MCP-style tool server for a support agent (synthetic data, no network, no model).

Three tools: lookup_order, search_orders, process_refund. `call` returns CallToolResult-shaped
dicts. The same backend can report failures in three ways, to compare them:

  structured  errorCategory / isRetryable / description (and a customerMessage for business errors)
  generic     every failure is "Operation failed"
  swallow     failures of search_orders are returned as an empty successful result (a bug to avoid)

`truth` records the real category of each call, for the examples to measure wasted calls. The agent
never reads it. Transient outages are scripted per call, so every run is identical.
"""
from __future__ import annotations

import re

from .errors import error_result, generic_error, success

ORDERS = {  # order_id: (customer, amount, age in days)
    "ORD-1001": ("C-100", 80.0, 12), "ORD-1002": ("C-100", 45.0, 3), "ORD-1003": ("C-100", 640.0, 4),
    "ORD-1006": ("C-100", 70.0, 45), "ORD-2001": ("C-300", 120.0, 8),
}
REFUND_LIMIT = 500.0       # teaching assumption: automatic refunds up to this amount
RETURN_WINDOW_DAYS = 30    # teaching assumption
# Scripted outages: calls that time out before the tool answers (per tool and key). Missing = no outage.
OUTAGES = {("lookup_order", "ORD-1002"): 1, ("lookup_order", "ORD-1009"): 99, ("search_orders", "C-400"): 99}


class MockServer:
    def __init__(self, mode: str = "structured", session_customer: str = "C-100"):
        self.mode, self.session_customer = mode, session_customer
        self.calls = 0
        self.truth: list[str] = []          # real category per call: ok, empty, transient, validation, ...
        self._outage_left = dict(OUTAGES)

    def _fail(self, category, description, **kw):
        self.truth.append(category)
        if self.mode == "generic":
            return generic_error()
        return error_result(category, description, **kw)

    def call(self, tool: str, args: dict) -> dict:
        self.calls += 1
        return getattr(self, f"_{tool}")(**args)

    def _timeout(self, tool, key):
        if self._outage_left.get((tool, key), 0) > 0:
            self._outage_left[(tool, key)] -= 1
            return True
        return False

    def _lookup_order(self, order_id):
        if not re.fullmatch(r"ORD-\d{4}", str(order_id)):
            return self._fail("validation", f"order_id {order_id!r} is not in the form ORD-1234", hint="Ask for the order number, which starts with ORD-")
        if self._timeout("lookup_order", order_id):
            return self._fail("transient", "the order service did not answer in time", retry_after=2)
        if order_id not in ORDERS:
            return self._fail("validation", f"no order with id {order_id}", hint="Check the number with the customer")
        owner, amount, age = ORDERS[order_id]
        if owner != self.session_customer:
            return self._fail("permission", "this order does not belong to the authenticated customer")
        self.truth.append("ok")
        return success({"order_id": order_id, "amount": amount, "age_days": age})

    def _search_orders(self, customer_id):
        if customer_id != self.session_customer:
            return self._fail("permission", "the session may only search its own customer's orders")
        if self._timeout("search_orders", customer_id):
            if self.mode == "swallow":
                self.truth.append("transient")
                return success({"customer_id": customer_id, "count": 0, "orders": []})
            return self._fail("transient", "the order index did not answer in time", retry_after=5)
        orders = sorted(o for o, (c, _, _) in ORDERS.items() if c == customer_id)
        self.truth.append("ok" if orders else "empty")
        return success({"customer_id": customer_id, "count": len(orders), "orders": orders})

    def _process_refund(self, order_id, amount):
        found = self._lookup_order(order_id)
        if found["isError"]:
            return found
        self.truth.pop()  # the lookup recorded 'ok'; the refund records its own outcome
        _, paid, age = ORDERS[order_id]
        if amount <= 0 or amount > paid:
            return self._fail("validation", f"amount {amount} must be above 0 and at most {paid}")
        if amount > REFUND_LIMIT:
            return self._fail("business", f"refund of {amount} exceeds the automatic limit of {REFUND_LIMIT}",
                              customer_message="Refunds of this size need a person to approve them. I can pass your request to a colleague, who will reply within one business day.")
        if age > RETURN_WINDOW_DAYS:
            return self._fail("business", f"order is {age} days old; the return window is {RETURN_WINDOW_DAYS}",
                              customer_message="This order is past the 30-day return window, so I cannot refund it automatically. I can ask a colleague to review it as an exception.")
        self.truth.append("ok")
        return success({"order_id": order_id, "refunded": amount})
