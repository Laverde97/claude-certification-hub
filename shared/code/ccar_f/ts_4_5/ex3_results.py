"""Example 3 — match results by custom_id and resubmit only what needs it.

Run: python3 -m ccar_f.ts_4_5.ex3_results
"""
from __future__ import annotations

import sys

from .model import CONTRACTS, make_request, process
from .recovery import follow_up


def main(argv: list[str]) -> None:
    requests = [make_request(cid, tokens) for cid, (tokens, _) in CONTRACTS.items()]
    results = process(requests, {cid: fault for cid, (_, fault) in CONTRACTS.items()})
    wrong = sum(q["custom_id"] != a["custom_id"] for q, a in zip(requests, results))
    print("order returned:", ", ".join(r["custom_id"] for r in results))
    print(f"matching by position would mislabel {wrong} of {len(results)} results")
    again, plan = follow_up(requests, results)
    for cid in sorted(plan):
        print(f"   {cid}: {plan[cid]}")
    print(f"second batch: {len(again)} requests")
    for r in again:
        print(f"   {r['custom_id']} (max_tokens {r['params']['max_tokens']})")
    second = process(again, {})
    print("second batch results:", sorted({r["result"]["type"] for r in second}))


if __name__ == "__main__":
    main(sys.argv[1:])
