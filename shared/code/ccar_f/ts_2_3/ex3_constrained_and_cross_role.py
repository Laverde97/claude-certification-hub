"""Example 3 — fetch_url versus load_document, and a scoped verify_fact with routing to the coordinator.

Run: python3 -m ccar_f.ts_2_3.ex3_constrained_and_cross_role
"""
from __future__ import annotations

import json
import sys

from .constrained import fetch_url, load_document
from .scoped import route_verification

URLS = [
    "https://docs.example.com/reports/2025-q3.pdf",
    "https://docs.example.com/login",
    "http://docs.example.com/reports/2025-q3.pdf",
    "https://evil.example.net/payload.pdf",
    "file:///etc/passwd",
    "https://user:***@docs.example.com/a.pdf",
    "https://reports.example.org/files/../admin.pdf",
]
REQUESTS = [
    {"claim_id": "stat-17", "value": 12},
    {"claim_id": "stat-17", "value": 14},
    {"claim_id": "stat-99", "value": 5},
    {"claim_id": "stat-23", "value": 8, "needs_calculation": True},
    {"claims": ["stat-17", "stat-23"], "claim_id": "stat-17", "value": 12},
]


def main(argv: list[str]) -> None:
    print("== fetch_url (generic) versus load_document (constrained)")
    for url in URLS:
        generic = fetch_url(url)
        strict = load_document(url)
        verdict = "accepted" if not strict["isError"] else "rejected: " + strict["description"]
        print(f"  {url}\n    fetch_url     accepted ({generic['content']})\n    load_document {verdict}")
    print("== synthesis agent: verify_fact or the coordinator")
    for request in REQUESTS:
        print(f"  {json.dumps(request, sort_keys=True)}\n    -> {json.dumps(route_verification(request), sort_keys=True)}")


if __name__ == "__main__":
    main(sys.argv[1:])
