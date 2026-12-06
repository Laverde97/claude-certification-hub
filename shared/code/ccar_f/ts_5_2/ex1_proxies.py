"""Example 1: the criteria against three proxies (sentiment, self-reported confidence, task length)."""
from __future__ import annotations

import sys

from .cases import CASES
from .triage import by_complexity, by_confidence, by_sentiment, decide

RULES = {"criteria": lambda c: decide(c).action, "sentiment": by_sentiment,
         "confidence": by_confidence, "complexity": by_complexity}


def main(argv: list[str] | None = None) -> None:
    print("case  request              expected  " + "".join(f"{n:<11}" for n in RULES))
    wrong = {n: [] for n in RULES}
    for case, expected in CASES:
        row = []
        for name, rule in RULES.items():
            got = rule(case)
            row.append(f"{got + ('' if got == expected else ' *'):<11}")
            if got != expected:
                wrong[name].append(case["id"])
        print(f"{case['id']}   {case['request']:<20} {expected:<9} " + "".join(row))
    print("\n* = differs from the expected action")
    for name, ids in wrong.items():
        print(f"{name:<11}: {len(CASES) - len(ids)}/{len(CASES)} match; misses {', '.join(ids) or 'none'}")
    print("\nA proxy that is right for a case is right by coincidence of its inputs, not because it looks at the policy.")


if __name__ == "__main__":
    main(sys.argv[1:])
