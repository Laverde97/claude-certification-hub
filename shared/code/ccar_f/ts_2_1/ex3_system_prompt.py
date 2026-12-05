"""Example 3 — a keyword-sensitive system prompt overrides good descriptions.

Run: python3 -m ccar_f.ts_2_1.ex3_system_prompt

The V2 tool set routes all six requests correctly on its descriptions. A system-prompt rule
that fires on the words "source" or "report" then pulls two unrelated requests to
verify_claim_against_source. Auditing the rule against realistic requests finds them; a rule
written about intent does not. (The router is a teaching model, not Claude's real behaviour.)
"""
from __future__ import annotations

import sys

from .catalog import INTENT_RULE, KEYWORD_RULE, V2, cases
from .router import audit_rule, evaluate


def show(label: str, rules) -> None:
    result = evaluate(V2, cases("v2"), rules)
    print(f"{label}: {result['counts']}")
    for query, expected, r in result["results"]:
        if r.outcome(expected) != "correct" or r.fired:
            note = f"rule fired -> {r.fired[0]}" if r.fired else "no rule fired"
            print(f"    {r.outcome(expected):7} chose {r.chosen:28} expected {expected:28} ({note}) | {query[:36]}")


def main(argv: list[str]) -> None:
    show("descriptions only        ", ())
    print(f"system prompt says: {KEYWORD_RULE.text!r}")
    show("with keyword rule        ", (KEYWORD_RULE,))
    print("audit of the keyword rule against the six requests:")
    for query, expected in audit_rule(KEYWORD_RULE, cases("v2")):
        print(f"    fires on {query[:50]!r}, but the request belongs to {expected}")
    print(f"\nsystem prompt says: {INTENT_RULE.text!r}")
    show("with intent rule         ", (INTENT_RULE,))
    print(f"audit of the intent rule: {audit_rule(INTENT_RULE, cases('v2')) or 'no unintended associations'}")


if __name__ == "__main__":
    main(sys.argv[1:])
