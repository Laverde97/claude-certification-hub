"""Example 4 — a combined workflow: Explore summary, then plan mode, then direct execution of small steps.

Run: python3 -m ccar_f.ts_3_4.ex4_workflow
"""
from __future__ import annotations

import sys

from .workflow import PlanModeSession, execute, explore, make_plan


def main(argv: list[str]) -> None:
    print("== 1. Explore subagent (read-only), thoroughness medium")
    s = explore("medium")
    for name, n, note in s.groups:
        print(f"  {name:18} {n:3} files  {note}")
    print(f"  summary returned to the main context: {s.tokens:,} tokens for {s.files} files")
    print("== 2. plan mode")
    sess = PlanModeSession()
    for action, target in (("read", "the summary"), ("shell-explore", "grep for the old logger"), ("edit", "api/orders.py"), ("write-plan", "migration plan")):
        print(f"  {action:14} {target:26} {sess.act(action, target)}")
    sess.plan = make_plan(s)
    print(f"  plan written: {len(sess.plan)} steps of at most 6 files")
    sess.approve()
    print("  plan approved")
    print("== 3. direct execution of each step")
    for title, rec in execute(sess):
        print(f"  {title:26} -> {rec}")
    print(f"  edits allowed after approval: {sum('edit' in l and 'allowed' in l for l in sess.log)}")


if __name__ == "__main__":
    main(sys.argv[1:])
