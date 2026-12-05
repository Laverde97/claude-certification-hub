"""Example 4 — a rule that never fires: wrong glob, misspelled key, wrong base, unbalanced brace.

Run: python3 -m ccar_f.ts_3_3.ex4_diagnosis
"""
from __future__ import annotations

import sys

from .diagnose import diagnose
from .fixtures import BROKEN_RULES, REPO_FILES


def main(argv: list[str]) -> None:
    print(f"== a repository of {len(REPO_FILES)} files; each rule is meant to reach some of them")
    for c in BROKEN_RULES:
        d = diagnose(c["case"], c["text"], REPO_FILES, c["intended"])
        print(f"-- {d.case}")
        print(f"  reaches {d.matched_intended} of the {d.intended} files it was meant for; {d.matched_repo} of {len(REPO_FILES)} files in the repository")
        if d.loads_at_launch:
            print("  loads at launch: no usable `paths`, so it is in context in every session")
        for f in d.findings:
            if f.level != "info":
                print(f"  {f.level}: {f.message}")
        if d.suggestion:
            print(f"  try: {d.suggestion[0]}   ({d.suggestion[1]})")
        elif d.matched_intended == d.intended and not d.loads_at_launch:
            print("  nothing to repair")


if __name__ == "__main__":
    main(sys.argv[1:])
