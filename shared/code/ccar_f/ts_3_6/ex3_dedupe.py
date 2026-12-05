"""Example 3 — prior findings in context against none, and a poster that deduplicates by line number.

Run: python3 -m ccar_f.ts_3_6.ex3_dedupe
"""
from __future__ import annotations

import sys

from .dedupe import COMMITS, review, simulate


def main(argv: list[str]) -> None:
    print("== issues present at each commit (fingerprint@line)")
    for name, present in COMMITS:
        print(f"  {name}: " + ", ".join(f"{i.fp}@{line}" for i, line in present))
    for strategy, title in (("none", "A. no prior findings in context: every run posts everything it sees"),
                            ("line", "B. no prior findings; the poster skips a comment on a path:line already commented"),
                            ("prior", "C. prior findings in context: report only new or still-unaddressed issues")):
        t = simulate(strategy)
        print(f"== {title}")
        for name, _ in COMMITS:
            row = [f"{fp}@{line}" for c, fp, line in t.posted if c == name]
            print(f"  {name}: posted {len(row)}: {', '.join(row) or 'nothing'}")
        print(f"  total inline comments: {t.total}; duplicates of an issue already commented: {t.duplicates}; still-unaddressed reminders (one summary line each): {t.reminders}")
    print("== what the reviewer reports at commit 2 with the commit 1 findings as context")
    first = review(COMMITS[0][1], None)
    for f in review(COMMITS[1][1], first):
        print(f"  {f.status:11} {f.fp}@{f.line}")
    print("  (refund-rounding was fixed, so it is not mentioned; export-null moved from line 6 to 9 and is still recognised)")
    print("== the same commit 2 with no prior findings: the reviewer cannot tell new from old")
    for f in review(COMMITS[1][1], None):
        print(f"  {f.status:11} {f.fp}@{f.line}")


if __name__ == "__main__":
    main(sys.argv[1:])
