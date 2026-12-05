"""Example 2 — the same six tasks with scoped and unscoped manifests, plus an illustrative error curve.

Run: python3 -m ccar_f.ts_2_3.ex2_selection
"""
from __future__ import annotations

import sys
from collections import Counter

from .selection import (ASSUMED_BASE_ERROR, ASSUMED_PER_EXTRA_TOOL, illustrative_error_rate, run, scoped,
                        unscoped)


def main(argv: list[str]) -> None:
    for label, manifest_for in (("scoped manifests", scoped), ("every tool for every agent", unscoped)):
        print(f"== {label}")
        results = run(manifest_for)
        for task, chosen, outcome in results:
            print(f"  {task.id} {task.role:15} {task.request[:46]:46} -> {str(chosen):17} {outcome}")
        counts = Counter(o for _, _, o in results)
        print("  totals: " + ", ".join(f"{k}={counts[k]}" for k in ("ok", "misuse", "routed", "wrong-tool", "stuck")))
    print(f"== ILLUSTRATIVE curve (assumption, not a measurement): base {ASSUMED_BASE_ERROR}, +{ASSUMED_PER_EXTRA_TOOL} per tool beyond 4")
    for n in (4, 8, 13, 30):
        print(f"  {n:2} tools -> assumed misselection {illustrative_error_rate(n):.3f}")


if __name__ == "__main__":
    main(sys.argv[1:])
