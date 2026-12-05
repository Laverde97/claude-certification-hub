"""Example 3 — examples that separate acceptable patterns from genuine issues.

Run: python3 -m ccar_f.ts_4_2.ex3_false_positives
"""
from __future__ import annotations

import sys

from .patterns import CASES, DEMOS, features, flags, score


def main(argv: list[str]) -> None:
    real = sum(c.real for c in CASES)
    print(f"== {len(CASES)} snippets, {real} genuine issues and {len(CASES) - real} acceptable patterns (ground truth: a teaching choice)")
    print("== precision and recall by reader (flagged / false positives / missed)")
    for label, reader, demos in (("no examples", "baseline", ()), ("4 examples, read literally", "literal", DEMOS[:4]),
                                 ("4 examples, read for their cues", "general", DEMOS[:4]), ("5 examples, read for their cues", "general", DEMOS)):
        s = score(reader, demos)
        print(f"  {label}: {s['flagged']} / {s['fp']} / {s['missed']}; precision {s['precision']:.2f}; recall {s['recall']:.2f}")
    print("== what the four-example cue reader does with each snippet (F = flagged)")
    for c in CASES:
        mark = "F" if flags(c, "general", DEMOS[:4]) else "-"
        verdict = "genuine" if c.real else "acceptable"
        wrong = " <-- wrong" if mark == "F" and not c.real or mark == "-" and c.real else ""
        print(f"  {c.cid} {mark} {verdict:10} {c.note}{wrong}")
    print("== the snippet the fifth example fixes")
    c13 = next(c for c in CASES if c.cid == "c13")
    print(f"  c13 flagged with 4 examples: {flags(c13, 'general', DEMOS[:4])}; with 5: {flags(c13, 'general', DEMOS)}")
    print(f"  features of c13: {sorted(features(c13.path, c13.code))}")


if __name__ == "__main__":
    main(sys.argv[1:])
