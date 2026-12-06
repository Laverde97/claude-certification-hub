"""Example 5: an escalation section for the system prompt, and an audit of which situations it demonstrates."""
from __future__ import annotations

import sys

from .prompt import EXAMPLES, RULES, THIN_EXAMPLES, THIN_RULES, audit, render


def main(argv: list[str] | None = None) -> None:
    print("--- thin prompt ---")
    print(render(THIN_RULES, THIN_EXAMPLES))
    gaps = audit(THIN_EXAMPLES)
    print(f"\nsituations with no example: {len(gaps)}")
    for action, kind in gaps:
        print(f"  {action:<9} {kind}")
    wrong = [(s, a) for s, a, k in THIN_EXAMPLES if (a, k) in {("escalate", "frustrated but covered"), ("escalate", "long but covered")}]
    print(f"examples that teach escalating where the criteria say resolve: {len(wrong)}")

    print("\n--- criteria with examples ---")
    print(render(RULES, EXAMPLES))
    print(f"\nsituations with no example: {len(audit(EXAMPLES))}")


if __name__ == "__main__":
    main(sys.argv[1:])
