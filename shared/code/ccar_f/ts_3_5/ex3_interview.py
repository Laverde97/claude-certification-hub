"""Example 3 — an interview that surfaces what the developer did not think of, and the design it changes.

Run: python3 -m ccar_f.ts_3_5.ex3_interview
"""
from __future__ import annotations

import sys

from .interview import ANSWERS, BASELINE, CONSIDERATIONS, QUESTION_COST, REQUEST, STATED, changed, design_after, interview, spec, worth_it


def main(argv: list[str]) -> None:
    print(f"== request: {REQUEST}  (already decided by the developer: {', '.join(sorted(STATED))})")
    print("== design if Claude simply starts to implement")
    for t, d in BASELINE.items():
        print(f"  {t:13} {d}")
    print(f"== interview for a team new to caching (chance of not having thought of a point 0.6; a question must save more than {QUESTION_COST})")
    qs = interview(STATED, 0.6)
    for n, (c, saving) in enumerate(qs, 1):
        print(f"  Q{n} [{c.topic}, finding it late costs {c.late_cost}, expected saving {saving}] {c.question}")
        for oid, answer, _ in c.options:
            print(f"        {oid}) {answer}")
    print("== the developer answers")
    for t, a in ANSWERS.items():
        c = next(x for x in CONSIDERATIONS if x.topic == t)
        print(f"  {t:13} {a}) {next(ans for oid, ans, _ in c.options if oid == a)}")
    print(f"== design after the interview: {len(changed(ANSWERS))} of {len(BASELINE)} decisions changed")
    after = design_after(ANSWERS)
    for t in BASELINE:
        mark = "changed" if t in changed(ANSWERS) else "same"
        print(f"  {t:13} [{mark}] {after[t]}")
    print("== the SPEC.md that a fresh session starts from")
    for line in spec(ANSWERS):
        print(f"  {line}")
    print("== is the interview worth it? (the same request, by how familiar the team is with caching)")
    for label, p in (("new to caching", 0.6), ("some experience", 0.3), ("has built many", 0.1)):
        saving, cost = worth_it(STATED, p)
        asked = len(interview(STATED, p))
        verdict = "interview" if saving > cost else "skip the interview"
        print(f"  {label:16} chance {p:4}: {asked} questions pay for themselves, saving {saving:5} against cost {cost:5} -> {verdict}")


if __name__ == "__main__":
    main(sys.argv[1:])
