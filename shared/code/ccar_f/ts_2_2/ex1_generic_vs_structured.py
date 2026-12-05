"""Example 1 — the same four failures with a generic error and with a structured error.

Run: python3 -m ccar_f.ts_2_2.ex1_generic_vs_structured
"""
from __future__ import annotations

import sys

from .agent import run_call
from .mock_server import MockServer

CASES = [
    ("transient: the order service times out once", "lookup_order", {"order_id": "ORD-1002"}),
    ("validation: an order number without the prefix", "lookup_order", {"order_id": "1001"}),
    ("business: refund above the automatic limit", "process_refund", {"order_id": "ORD-1003", "amount": 640.0}),
    ("permission: an order of another customer", "lookup_order", {"order_id": "ORD-2001"}),
]
AGENTS = [("structured", "structured", "structured"), ("generic + blind retry", "generic", "blind"), ("generic + give up", "generic", "giveup")]


def main(argv: list[str]) -> None:
    for title, tool, args in CASES:
        print(f"== {title}")
        for label, mode, policy in AGENTS:
            server = MockServer(mode)
            out = run_call(server, tool, args, policy)
            wasted = server.calls - 1 if server.truth[0] != "transient" else 0   # repeating a call that cannot succeed
            recoverable = server.truth[0] == "transient" and server.truth[-1] != "ok"
            flag = "  [recoverable failure abandoned]" if recoverable else ""
            print(f"  {label:22} calls={server.calls} wasted={wasted} action={out.decision.action}{flag}")
            print(f"  {'':22} says: {out.message}")


if __name__ == "__main__":
    main(sys.argv[1:])
