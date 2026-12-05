"""Example 2 — the four error categories as the server returns them, and a lint for error payloads.

Run: python3 -m ccar_f.ts_2_2.ex2_categories_and_lint
"""
from __future__ import annotations

import json
import sys

from .errors import lint_error_payload, parse
from .mock_server import MockServer

CALLS = [
    ("transient", "lookup_order", {"order_id": "ORD-1002"}),
    ("validation", "lookup_order", {"order_id": "1001"}),
    ("business", "process_refund", {"order_id": "ORD-1006", "amount": 70.0}),
    ("permission", "lookup_order", {"order_id": "ORD-2001"}),
]
BAD = [
    ("a business error marked retryable", {"errorCategory": "business", "isRetryable": True, "description": "over the limit", "customerMessage": "A colleague will review it."}),
    ("a business error with no customer message", {"errorCategory": "business", "isRetryable": False, "description": "over the limit"}),
    ("a customer message that exposes internals", {"errorCategory": "business", "isRetryable": False, "description": "over the limit", "customerMessage": "Exception at orders.internal:5432, see stack"}),
    ("a category the agent has no rule for", {"errorCategory": "oops", "isRetryable": False, "description": "something"}),
    ("a transient error marked not retryable", {"errorCategory": "transient", "isRetryable": False, "description": "timeout"}),
]


def main(argv: list[str]) -> None:
    for expected, tool, args in CALLS:
        result = MockServer().call(tool, args)
        is_error, payload = parse(result)
        print(f"{expected:10} isError={is_error}  {json.dumps(payload, sort_keys=True)}")
        print(f"{'':10} lint: {lint_error_payload(payload) or 'consistent'}")
    print("\npayloads the lint rejects:")
    for label, payload in BAD:
        print(f"  {label}: {lint_error_payload(payload)}")


if __name__ == "__main__":
    main(sys.argv[1:])
