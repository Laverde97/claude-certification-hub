"""Example 3 — a `/memory`-style report, and "a new teammate does not get the rule".

Run: python3 -m ccar_f.ts_3_1.ex3_memory_diagnosis
"""
from __future__ import annotations

import sys

from .fixtures import ALICE_LOCAL, ALICE_USER_WITH_RULE, BOB_USER, RULE_SNIPPET, TRACKED
from .report import diagnose_missing_rule, find_conflicts, loaded_report, person_view

RULE_AT_PROJECT_LEVEL = "- New endpoints must include a contract test.\n"


def main(argv: list[str]) -> None:
    alice = person_view(TRACKED, user=ALICE_USER_WITH_RULE, local=ALICE_LOCAL, launch="packages/api")
    bob = person_view(TRACKED, user=BOB_USER, launch="packages/api")
    print("== Alice's report (launched in packages/api)")
    for line in loaded_report(alice, "Alice /memory"):
        print(line)
    print("== Bob's report: same repository, his own user file")
    for line in loaded_report(bob, "Bob /memory"):
        print(line)
    print(f"== who gets the rule {RULE_SNIPPET!r}")
    # packages/api/CLAUDE.md imports api-style.md, which already holds the rule: remove it to reproduce the bug
    broken_repo = dict(TRACKED)
    broken_repo["docs/standards/api-style.md"] = "# API style\n- Endpoints return JSON with a stable error object.\n"
    views = {"Alice": person_view(broken_repo, user=ALICE_USER_WITH_RULE, launch="packages/api"),
             "Bob": person_view(broken_repo, user=BOB_USER, launch="packages/api")}
    d = diagnose_missing_rule(RULE_SNIPPET, views)
    for name, row in d["rows"].items():
        print(f"  {name:6} gets it: {row['gets_it']}  from: {row['from']}")
    print(f"  verdict: {d['verdict']}")
    print("== the fix: put the rule in the project file (here, through the imported standards file) and compare again")
    fixed = {"Alice": person_view(TRACKED, user=ALICE_USER_WITH_RULE, launch="packages/api"),
             "Bob": person_view(TRACKED, user=BOB_USER, launch="packages/api")}
    d2 = diagnose_missing_rule(RULE_SNIPPET, fixed)
    print(f"  Alice from: {d2['rows']['Alice']['from']}")
    print(f"  Bob   from: {d2['rows']['Bob']['from']}")
    print(f"  verdict: {d2['verdict']}")
    print("== contradictory levels: the project says Always squash, Bob's user file says Never squash")
    for c in find_conflicts(bob):
        print(f"  conflict on {c['subject']!r}: always={c['always']} never={c['never']}")
    print("  the model reports the clash and picks no winner: the documentation says conflicting instructions may be resolved arbitrarily")


if __name__ == "__main__":
    main(sys.argv[1:])
