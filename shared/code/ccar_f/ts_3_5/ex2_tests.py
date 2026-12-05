"""Example 2 — test-first iteration on a migration script, against describing each bug in prose.

Run: python3 -m ccar_f.ts_3_5.ex2_tests
"""
from __future__ import annotations

import sys

from .suite import SUITE, FIRST_ATTEMPT, run_suite
from .testloop import prose_messages_loop, report_loop


def main(argv: list[str]) -> None:
    first = run_suite(FIRST_ATTEMPT)
    print(f"== the suite, written before the code: {len(SUITE)} tests")
    for r in first:
        print(f"  {r.kind:11} {r.name}")
    print("== test-first loop: every revision receives the failing-test report")
    loop = report_loop()
    for i, rnd in enumerate(loop):
        print(f"-- {rnd.label}: {len(rnd.failing)} of {len(SUITE)} tests failing")
        for r in rnd.failing:
            print(f"     {r.line()}")
    revisions = len(loop) - 1
    print("== prose loop: one symptom is described per message")
    prose = prose_messages_loop()
    for i, rnd in enumerate(prose):
        names = ", ".join(r.name for r in rnd.failing) or "none"
        print(f"-- {rnd.label if i == 0 else f'message {i}: ' + rnd.label}")
        print(f"     the suite would report {len(rnd.failing)} failing: {names}")
    messages = len(prose) - 1
    print("== comparison")
    print(f"  test-first: 1 message with the suite, then {revisions} revisions until all {len(SUITE)} tests pass")
    regressions = [(i, r.name) for i in range(1, len(prose)) for r in prose[i].failing if r.name not in {x.name for x in prose[i - 1].failing}]
    print(f"  prose: {messages} messages until all {len(SUITE)} tests pass")
    for i, n in regressions:
        print(f"  prose: {n} passed before message {i} and fails after it; a person re-running the script by hand may not notice")
    print(f"  test-first: the same regression was reported in revision 1 ({loop[1].failing[0].name}) and fixed in revision 2")

if __name__ == "__main__":
    main(sys.argv[1:])
