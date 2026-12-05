"""Example 4 — self-review against an independent instance, and test generation with and without context.

Run: python3 -m ccar_f.ts_3_6.ex4_isolation
"""
from __future__ import annotations

import sys

from .isolation import ASSUMPTIONS, DEFECTS, generate, review, standards_reach_the_run


def main(argv: list[str]) -> None:
    print("== illustrative assumption: the generating session carries these assumptions")
    for k, v in ASSUMPTIONS.items():
        print(f"  {k}: {v}")
    print(f"== {len(DEFECTS)} defects in the generated change")
    for d in DEFECTS:
        tag = f"rooted in {d.rooted_in}" if d.rooted_in else ("needs the ticket" if d.needs_ticket else "plain")
        print(f"  {d.key:17} {d.where:22} ({tag})")
    for title, shares, ticket in (("self-review in the generating session", True, False),
                                  ("independent instance, diff only", False, False),
                                  ("independent instance, diff and ticket passed in the prompt", False, True)):
        found = review(shares, ticket)
        missed = [d.key for d in DEFECTS if d.key not in found]
        print(f"== {title}: found {len(found)} of {len(DEFECTS)}")
        print(f"  missed: {', '.join(missed) or 'none'}")
    print("== test generation for apply_discount: 12 candidate scenarios, the suite already covers 'expired' and 'percentage'")
    for title, existing, standards in (("no context", False, False), ("existing tests in context", True, False), ("existing tests and CLAUDE.md standards", True, True)):
        g = generate(existing, standards)
        print(f"  {title:42} proposed {len(g.proposed):2}; duplicates {g.duplicates}; low-value {g.low_value}; new valuable {g.valuable_new}; hand-built setups {g.hand_built_setup}")
    print("== do the standards reach a CI run?")
    for title, bare, pasted in (("plain `claude -p`", False, False), ("`claude -p --bare`", True, False), ("`claude -p --bare`, standards pasted in the prompt", True, True)):
        print(f"  {title:52} -> {standards_reach_the_run(bare, pasted)}")


if __name__ == "__main__":
    main(sys.argv[1:])
