"""Example 2 — what the prerequisite gate checks, call by call.

Run: python3 -m ccar_f.ts_1_4.ex2_prerequisites

The gate checks facts the APPLICATION recorded (not what the model claims): a verified
customer id from get_customer, an order from lookup_order owned by that customer, an amount
no larger than the order total, and an amount within the limit an agent may approve.
"""
from __future__ import annotations

import sys

from .workflow import State, execute

CALLS = [
    ("process_refund", {"order_id": "BR-5002", "amount": 75.0}),
    ("get_customer", {"email": "ana@example.org"}),
    ("process_refund", {"order_id": "BR-5002", "amount": 75.0}),
    ("lookup_order", {"order_id": "BR-5002"}),
    ("process_refund", {"order_id": "BR-5002", "amount": 75.0}),
    ("lookup_order", {"order_id": "BR-5001"}),
    ("process_refund", {"order_id": "BR-5001", "amount": 900.0}),
    ("process_refund", {"order_id": "BR-5001", "amount": 180.0}),
    ("lookup_order", {"order_id": "BR-5003"}),
    ("process_refund", {"order_id": "BR-5003", "amount": 950.0}),
]


def main(argv: list[str]) -> None:
    state = State()
    for name, args in CALLS:
        content, is_error = execute(name, args, state, enforce=True)
        detail = "; ".join(content["missing_prerequisites"]) if is_error else "executed"
        print(f"[{name:<14} {args.get('order_id', args.get('email'))}] {'BLOCKED: ' if is_error else ''}{detail}")


if __name__ == "__main__":
    main(sys.argv[1:])
