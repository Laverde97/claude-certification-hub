"""Example 4 — fix interacting issues together, independent issues one at a time.

Run: python3 -m ccar_f.ts_3_5.ex4_batching
"""
from __future__ import annotations

import sys

from .fixtures import INITIAL
from .issues import ISSUES, Outcome, all_at_once, by_cluster, clusters, edges, recommend, sequential


def show(title: str, out: Outcome) -> None:
    print(f"== {title}")
    for s in out.steps:
        ch = "; ".join(f"{k} {a}->{b}" for k, a, b in s.changes) or "no change"
        extra = f"; REGRESSION in {', '.join(s.regressions)}" if s.regressions else ""
        print(f"  message {s.message}: fix {'+'.join(s.fixed)}: {ch}{extra}; failing now: {', '.join(s.failing_after) or 'none'}")
    verdict = "all issues pass" if out.solved else "NOT SOLVED"
    n = len(out.steps)
    print(f"  result: {verdict} after {n} message{'s' if n != 1 else ''}, {out.edits} edits ({out.churn} overwritten later), {out.regressions} regressions")


def main(argv: list[str]) -> None:
    print("== issues and the settings each one touches")
    for i in ISSUES:
        print(f"  {i.key}  {i.title:48} {', '.join(i.touches)}")
    print(f"  initial settings: {INITIAL}")
    print("== interaction graph: issues that touch the same setting")
    for a, b, shared in edges():
        print(f"  {a} -- {b} (share {shared})")
    print(f"  clusters: {' '.join('[' + ' '.join(g) + ']' for g in clusters())}")
    show("strategy 1: one issue per message, in the order they fail", sequential())
    independent = [i for i in ISSUES if i.key in ("C", "D", "E")]
    show("strategy 1 again, on the independent issues only (C, D, E)", sequential(independent))
    show("strategy 2: one message per cluster", by_cluster())
    show("strategy 3: everything in one message", all_at_once())
    print("== recommendation per cluster")
    for g, what in recommend():
        print(f"  [{' '.join(g)}] {what}")


if __name__ == "__main__":
    main(sys.argv[1:])
