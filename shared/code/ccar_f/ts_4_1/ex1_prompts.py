"""Example 1 — three prompts on the same fixed cases: vague, confidence-filtered and explicit.

Run: python3 -m ccar_f.ts_4_1.ex1_prompts
"""
from __future__ import annotations

import sys

from .fixtures import CASES
from .reviewer import CONFIDENCE_THRESHOLD, MODES, comment_cases, mean_confidence, score

TITLES = {
    "vague": "vague: 'make sure the comments are right' (flag anything that looks off)",
    "confidence": f"confidence: 'be careful; keep only the findings you are very sure of' (threshold {CONFIDENCE_THRESHOLD})",
    "explicit": "explicit: 'report a comment only if the code does something other than what it says; report bugs and security holes; never report naming, formatting or house-style choices'",
}


def main(argv: list[str]) -> None:
    real = sum(c.real for c in CASES)
    print(f"== {len(CASES)} cases, {real} worth reporting (policy: comment contradictions, bugs, security issues)")
    for mode in MODES:
        s = score(mode)
        print(f"== {TITLES[mode]}")
        print(f"  all cases: flagged {s.flagged}; true positives {s.true_positives}; false positives {s.false_positives}; missed {s.missed}; precision {s.precision:.2f}; recall {s.recall:.2f}")
        c = score(mode, comment_cases())
        print(f"  comments only: flagged {c.flagged}; false positives {c.false_positives}; precision {c.precision:.2f}")
    print("== mean self-reported confidence of what the confidence prompt keeps, in the comment category")
    cm = comment_cases()
    print(f"  true findings {mean_confidence('confidence', cm, True):.0f}; false findings {mean_confidence('confidence', cm, False):.0f}")
    print("== the confidence prompt at other thresholds: precision barely moves until recall collapses")
    for th in (60, 70, 80, 90):
        t = score("confidence", threshold=th)
        print(f"  threshold {th}: flagged {t.flagged:2}; precision {t.precision:.2f}; recall {t.recall:.2f}")
    print("== what the explicit prompt still gets wrong (teaching choices)")
    for case in CASES:
        if case.hard:
            print(f"  {case.cid} ({case.hard}): {case.text}")


if __name__ == "__main__":
    main(sys.argv[1:])
