"""Example 4 — a valid empty result is not an access failure.

Run: python3 -m ccar_f.ts_2_2.ex4_empty_vs_failure
"""
from __future__ import annotations

import sys

from .agent import run_call
from .mock_server import MockServer

CASES = [
    ("customer with orders", "C-100", "C-100"),
    ("customer with no orders (valid empty)", "C-200", "C-200"),
    ("order index down for this customer", "C-400", "C-400"),
    ("searching another customer's orders", "C-100", "C-300"),
]


def main(argv: list[str]) -> None:
    for title, session, wanted in CASES:
        print(f"== {title}")
        for mode in ("swallow", "structured"):
            server = MockServer(mode, session_customer=session)
            out = run_call(server, "search_orders", {"customer_id": wanted})
            print(f"  {mode:10} truth={server.truth[-1]:10} attempts={out.attempts} action={out.decision.action}")
            print(f"  {'':10} says: {out.message}")


if __name__ == "__main__":
    main(sys.argv[1:])
