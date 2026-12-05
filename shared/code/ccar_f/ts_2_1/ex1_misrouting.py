"""Example 1 — overlapping descriptions cause misrouting.

Run: python3 -m ccar_f.ts_2_1.ex1_misrouting

Two generic tools, analyze_content and analyze_document, have near-identical descriptions.
The teaching router (not Claude's real mechanism) scores six requests and finds nothing that
separates them: every choice is ambiguous. The linter and the overlap check say why.
"""
from __future__ import annotations

import sys

from .catalog import V0, cases
from .router import CHECKS, evaluate, lint_description, lint_overlap


def main(argv: list[str]) -> None:
    for t in V0:
        print(f"{t.name}: {t.description!r}")
    print()
    result = evaluate(V0, cases("v0"))
    for query, expected, r in result["results"]:
        print(f"{r.outcome(expected):9} -> {r.chosen:16} scores={r.scores}  | {query[:52]}")
    print(f"\ncounts: {result['counts']}")
    print("\nwhat the linter sees:")
    for t in V0:
        lint = lint_description(t)
        print(f"  {t.name}: {lint['sentences']} sentence(s); missing {[CHECKS[m].split(' (')[0] for m in lint['missing']]}")
    for a, b, sim in lint_overlap(V0):
        print(f"  overlap: {a} vs {b} share {sim:.0%} of their words")


if __name__ == "__main__":
    main(sys.argv[1:])
