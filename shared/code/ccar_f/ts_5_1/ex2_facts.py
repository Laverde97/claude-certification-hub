"""Example 2: a ledger for a session with two issues, rebuilt into every request."""
from __future__ import annotations

import sys

from .history import vague_summary, TURNS
from .ledger import Ledger, build_request


def main(argv: list[str] | None = None) -> None:
    ledger = Ledger()
    ledger.set_customer(name_on_account="R. Okafor", tier="standard")
    ledger.record("repair", "customer, turn 1", claim="DW-7731", purchase_date="2024-08-14")
    ledger.record("repair", "customer, turn 3", deposit_paid="45.00", promised="technician within 5 working days")
    ledger.record("billing", "invoice lookup", invoice="INV-2093", disputed_amount="118.40", status="open")

    summary = vague_summary(TURNS)["text"]
    request = build_request(ledger, summary, ["assistant: I will note the seal.", "user: No, go ahead."],
                            "Book the visit and confirm what is still open.")
    print(request)

    billing = lambda: [x for x in ledger.render().splitlines() if x.startswith("billing.")]
    print("\n--- billing lines before and after a later lookup reports new figures ---")
    print("\n".join(billing()))
    ledger.record("billing", "invoice lookup, later call", disputed_amount="96.40", status="credit pending")
    print("->")
    print("\n".join(billing()))


if __name__ == "__main__":
    main(sys.argv[1:])
