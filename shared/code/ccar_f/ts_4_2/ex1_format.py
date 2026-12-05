"""Example 1 — detailed instructions alone against 1 to 4 demonstrations of the target format.

Run: python3 -m ccar_f.ts_4_2.ex1_format
"""
from __future__ import annotations

import sys

from .formatting import ISSUES, INSTRUCTIONS, SLOTS_NO_EXAMPLES, conformance_rate, demo_texts, render, run_all, severity_accuracy, DEMOS


def main(argv: list[str]) -> None:
    n = len(run_all())
    print(f"== instructions: {INSTRUCTIONS!r}")
    print(f"== {len(ISSUES)} issues x 5 runs = {n} findings; a finding conforms when it is 'path:line | issue | severity: <level> | fix: <text>'")
    print("== sample of what instructions alone produced (run 0, first four issues)")
    for issue, text in run_all()[:4]:
        print(f"  {text}")
    ids = ("d1", "d2", "d3", "d4")
    print("== by number of target-format examples (the first k of four, one per severity level, in order low to critical)")
    for k in range(0, 5):
        out = run_all(demo_texts(ids[:k]) if k else ())
        label = "example" if k == 1 else "examples"
        print(f"  {k} {label}: conformance {conformance_rate(out):.2f}; severity equal to the issue's {severity_accuracy(out):.2f}")
    print("== three examples that disagree: two in the target format, one without a fix")
    mixed = (demo_texts(("d1",))[0], render(DEMOS[1], "no-fix"), demo_texts(("d3",))[0])
    print(f"  conformance {conformance_rate(run_all(mixed)):.2f}")
    print("== three examples that agree on format but all show severity 'high'")
    out = run_all(demo_texts(("h1", "h2", "h3")))
    print(f"  conformance {conformance_rate(out):.2f}; severity equal to the issue's {severity_accuracy(out):.2f}")
    print(f"== instructions-only slot table (teaching choice): {SLOTS_NO_EXAMPLES}")


if __name__ == "__main__":
    main(sys.argv[1:])
