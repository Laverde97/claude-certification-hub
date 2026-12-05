"""Example 3 — a multi-concern request: decompose, investigate in parallel, resolve once.

Run: python3 -m ccar_f.ts_1_4.ex3_multi_concern

"BR-5001 arrived damaged, I moved house, and I never got points for BR-5001." Three distinct
items. The customer record is fetched once and shared; the items are investigated in
parallel; the customer gets one unified resolution instead of three partial replies.
"""
from __future__ import annotations

import sys

from .workflow import resolve_multi_concern

CONCERNS = [
    {"kind": "damaged item", "order_id": "BR-5001"},
    {"kind": "address change"},
    {"kind": "missing points", "order_id": "BR-5001"},
]


def main(argv: list[str]) -> None:
    result = resolve_multi_concern("ana@example.org", CONCERNS)
    for item in result["items"]:
        print(f"[item] {item['concern']:<15} finding: {item['finding']:<45} action: {item['action']}")
    print(f"[resolution for {result['customer_id']}] {result['resolution']}")
    big = resolve_multi_concern("ana@example.org", [{"kind": "damaged item", "order_id": "BR-5003"}])
    print(f"[policy] BR-5003 (950.00): {big['items'][0]['action']}")


if __name__ == "__main__":
    main(sys.argv[1:])
