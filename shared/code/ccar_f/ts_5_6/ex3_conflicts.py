"""Example 3: credible documents that disagree. Picking a number with a rule, against annotating and letting the coordinator decide."""
from __future__ import annotations

import sys

from .engine import RULES, annotate, blocking, classify, decide, fmt, merge, resolve_arbitrary
from .world import ebike_outputs


def main(argv: list[str] | None = None) -> None:
    claims = [c for c in merge(ebike_outputs()) if not blocking(c)]
    findings = classify(claims)
    print("== A. one finding per topic and period (documents agree, differ, stand alone, or are undated)")
    for f in findings:
        print(f"  {f.topic:<24} {f.period or '-':<5} {f.status:<8} {', '.join(fmt(c) for c in f.claims)}")
    conflict = next(f for f in findings if f.status == "conflict")

    print(f"\n== B. anti-pattern: choose with a rule ({conflict.topic}, {conflict.period})")
    for rule in RULES:
        print(f"  rule '{rule}': the report says {resolve_arbitrary(conflict, rule):.2f} %")
    print("  four rules, three different numbers; none of the lines mentions that two documents disagree, or why")

    print("\n== C. correction: keep both values with their sources, then let the coordinator decide with a stated basis")
    print("\n".join("  " + line for line in annotate(conflict)))
    d = decide(conflict, "c01", "the question asks for the main mode of the commuting trip, which is how the survey counts; the trade figure counts weekly use")
    print(f"  coordinator keeps {d.chosen} ({fmt(next(c for c in conflict.claims if c.cid == d.chosen))}); alternatives still in the record: {', '.join(f'{c.cid} ({fmt(c)})' for c in d.alternatives)}")
    for label, args in (("no basis", (conflict, "c01", "  ")), ("claim not in the finding", (conflict, "c09", "a reason"))):
        try:
            decide(*args)
        except ValueError as err:
            print(f"  refused ({label}): {err}")

    print("\n== D. one document with two values is not a conflict between sources")
    both = next(f for f in findings if f.status == "recheck")
    print(f"  {both.topic}: {', '.join(f'{c.cid} {fmt(c)}' for c in both.claims)} share the URL {both.claims[0].url}")
    try:
        decide(both, "c10", "newest")
    except ValueError as err:
        print(f"  refused: {err}; the claims go back to the subagent to re-read the document")


if __name__ == "__main__":
    main(sys.argv[1:])
