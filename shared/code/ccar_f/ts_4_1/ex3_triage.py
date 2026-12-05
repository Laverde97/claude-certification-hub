"""Example 3 — report bugs and security, skip minor categories, disable a noisy category while its prompt is repaired.

Run: python3 -m ccar_f.ts_4_1.ex3_triage
"""
from __future__ import annotations

import sys

from .reviewer import comment_cases, score
from .triage import DISABLE_BELOW, REENABLE_AT, STAGES, disabled_forever, never_fixed, run, should_disable, should_reenable


def main(argv: list[str]) -> None:
    weeks = run()
    print(f"== rules: disable a category whose posted precision is under {DISABLE_BELOW:.2f}; re-enable when a shadow trial reaches {REENABLE_AT:.2f}")
    print("  week  posted  correct  precision  trust  real findings acted on  stage")
    for st, w in zip(STAGES, weeks):
        p = "  n/a" if w.precision is None else f"{w.precision:5.2f}"
        print(f"  {w.number:4}  {w.posted:6}  {w.true_positives:7}  {p:>9}  {w.trust:5.2f}  {w.acted_on:22.1f}  {st.label}")
    vague = score("vague", comment_cases())
    print(f"== the comment category on the vague prompt: precision {vague.precision:.2f}; disable? {should_disable(vague.precision)}")
    for mode in ("confidence", "explicit"):
        s = score(mode, comment_cases())
        print(f"== shadow trial, {mode} prompt: precision {s.precision:.2f}; re-enable at {REENABLE_AT:.2f}? {should_reenable(mode)}")
    total = sum(w.acted_on for w in weeks)
    print("== real findings acted on over all weeks")
    print(f"  triage and repair: {total:.1f}")
    print(f"  never changed (vague prompt on everything): {sum(w.acted_on for w in never_fixed()):.1f}")
    print(f"  comment category disabled and never repaired: {sum(w.acted_on for w in disabled_forever()):.1f}")


if __name__ == "__main__":
    main(sys.argv[1:])
