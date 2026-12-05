"""Example 4 — extraction from documents with varied structures, with and without demonstrations.

Run: python3 -m ccar_f.ts_4_2.ex4_extraction
"""
from __future__ import annotations

import sys

from .extraction import DEMOS, DOCS, extract, learn, measure


def main(argv: list[str]) -> None:
    m0 = measure()
    print(f"== {len(DOCS)} documents x 3 fields = {m0['fields']} fields; {m0['present']} have a value in the document and {m0['absent']} do not")
    print("== rows: what is in the prompt. nullable = null allowed when nothing is found; required = instructions say every field must be filled")
    scenarios = (
        ("instructions alone, nullable", (), False),
        ("instructions alone, required", (), True),
        ("2 examples, both plain format, required", DEMOS[:2], True),
        ("2 examples (plain + varied formats), required", (DEMOS[0], DEMOS[2]), True),
        ("3 examples (plain, varied, one with nulls), required", (DEMOS[0], DEMOS[2], DEMOS[3]), True),
    )
    for label, demos, required in scenarios:
        m = measure(demos, required)
        print(f"  {label}: correct {m['correct']}/{m['fields']}; null where a value exists {m['null']}/{m['present']} ({m['null_rate']:.2f}); "
              f"wrong value {m['wrong']}/{m['present']} ({m['wrong_rate']:.2f}); fabricated where none exists {m['fabricated']}/{m['absent']} ({m['fabricated_rate']:.2f})")
    print("== one document through the three-example prompt")
    best = learn((DEMOS[0], DEMOS[2], DEMOS[3]))
    for did in ("t04", "t06", "t11"):
        doc = next(d for d in DOCS if d.did == did)
        print(f"  {did}: extracted {extract(doc.text, best, True)}; truth {doc.truth}")
    print("== the same documents with instructions alone, required")
    plain = learn(())
    for did in ("t04", "t06", "t11"):
        doc = next(d for d in DOCS if d.did == did)
        print(f"  {did}: extracted {extract(doc.text, plain, True)}")


if __name__ == "__main__":
    main(sys.argv[1:])
