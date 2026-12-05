"""Example 2 — ambiguous tool selection: examples read literally against examples read for their reasoning.

Run: python3 -m ccar_f.ts_4_2.ex2_ambiguous
"""
from __future__ import annotations

import sys

from .ambiguity import EXAMPLES, REQUESTS, READERS, decide_default, decide_general, decide_literal, evaluate, features, jaccard, precedence


def main(argv: list[str]) -> None:
    print(f"== tools in list order: lookup_customer, lookup_order, check_policy; {len(REQUESTS)} new requests")
    print("== precedence the reasoning reader keeps from three examples (cue beats cue)")
    for a, b in sorted(precedence(EXAMPLES[:3])):
        print(f"  {a} beats {b}")
    print("== each new request: truth, then default / literal / general with three examples")
    for request, truth, why in REQUESTS:
        row = (decide_default(request), decide_literal(request, EXAMPLES[:3]), decide_general(request, EXAMPLES[:3]))
        print(f"  truth {truth:15} | {row[0]:15} {row[1]:15} {row[2]:15} | {why}")
    print("== totals (correct / wrong / asked)")
    for label, reader, ex in (("instructions alone", "default", ()), ("3 examples, read literally", "literal", EXAMPLES[:3]),
                              ("3 examples, read for reasoning", "general", EXAMPLES[:3]), ("4 examples, read for reasoning", "general", EXAMPLES)):
        r = evaluate(reader, ex)
        print(f"  {label}: {r['correct']} / {r['wrong']} / {r['asked']}")
    print("== how close the nearest example is, by request (Jaccard on words; the literal reader needs 0.50)")
    for request, _, _ in REQUESTS[:4]:
        print(f"  {max(jaccard(request, e.request) for e in EXAMPLES[:3]):.2f}  {request}")


if __name__ == "__main__":
    main(sys.argv[1:])
