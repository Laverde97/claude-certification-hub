"""Invented backend for a tenant helpdesk: a directory, a policy table and call counting. No network."""
from __future__ import annotations

TENANTS = [
    {"id": "T-301", "name": "A. Mendoza", "unit": "4B", "building": "Quay House", "lease": "L-8841"},
    {"id": "T-418", "name": "A. Mendoza", "unit": "12A", "building": "Mill Court", "lease": "L-9270"},
    {"id": "T-207", "name": "R. Haines", "unit": "2C", "building": "Quay House", "lease": "L-7716"},
]

# What the written policy says about each kind of request.
#   covered         : the policy states what the agent may do
#   needs_exception : the policy states a rule that only a person may waive
#   silent          : the policy does not mention this kind of request at all
POLICY = {
    "rent_receipt": "covered",
    "repair_in_unit": "covered",
    "parking_swap": "covered",
    "rent_date_shift": "needs_exception",
    "own_contractor_work": "silent",
}


class Calls:
    """Counts backend calls so that the examples can show what a decision cost."""

    def __init__(self) -> None:
        self.log: list[str] = []

    def find_tenant(self, name: str) -> list[dict]:
        self.log.append(f"find_tenant({name!r})")
        return [t for t in TENANTS if t["name"] == name]

    def book_repair(self, tenant: dict, issue: str) -> str:
        self.log.append(f"book_repair({tenant['id']})")
        return f"Booked '{issue}' for {tenant['building']}, unit {tenant['unit']} ({tenant['id']})."

    def read_account(self, tenant_id: str) -> str:
        self.log.append(f"read_account({tenant_id})")
        return "account read"

    def read_tickets(self, tenant_id: str) -> str:
        self.log.append(f"read_tickets({tenant_id})")
        return "tickets read"
