"""Example 2 — retry everything against retry only what can be corrected (8 documents).

Run: python3 -m ccar_f.ts_4_4.ex2_limits
"""
from __future__ import annotations

import sys

from .corpus import CORPUS
from .loop import run, summary, unfaithful

SETUPS = (("blind retry, po_number may not be null", "blind", False),
          ("blind retry, po_number may be null", "blind", True),
          ("classified retry, po_number may be null", "classified", True))


def main(argv: list[str]) -> None:
    print(f"== {len(CORPUS)} documents, at most 3 attempts each")
    for label, policy, nullable in SETUPS:
        outcomes = [run(d, policy, nullable=nullable) for d in CORPUS]
        s = summary(outcomes)
        print(f"== {label}")
        print(f"   calls {s['calls']}, accepted {s['accepted']}, to review {s['review']}, "
              f"accepted but not what the document says {s['accepted_but_wrong']}")
        for o in outcomes:
            if o["status"] == "review":
                print(f"   review {o['doc']} after {o['attempts']}: {', '.join(e['code'] for e in o['errors'])}")
            elif unfaithful(o):
                print(f"   WRONG  {o['doc']} after {o['attempts']}: passed every check")


if __name__ == "__main__":
    main(sys.argv[1:])
