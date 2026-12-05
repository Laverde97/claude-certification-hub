"""Example 2: what per-file reports leave open, and what two further steps add."""
from __future__ import annotations

import sys

from .passes import FILES, LOCAL, conflicts, data_flow, mismatches, plan


def main(argv: list[str] | None = None) -> None:
    for kind, target in plan(list(FILES)):
        print(f"pass: {kind:<12} {target}")
    print("\nJoined per-file reports (the shortcut):")
    for name, verdicts in LOCAL.items():
        for pattern, verdict in verdicts:
            print(f"  {name}: {verdict} {pattern}")
    print("\nConsistency step:")
    for pattern, verdicts in conflicts(LOCAL).items():
        print(f"  CONFLICT {pattern}: flagged in {verdicts['flag']}, accepted in {verdicts['accept']}")
    print("\nIntegration pass, data between files:")
    bad = mismatches(FILES)
    for flow in data_flow(FILES):
        mark = "MISMATCH" if flow in bad else "ok"
        print(f"  {mark:<8} {flow[0]}: {flow[1]} -> {flow[2]}")


if __name__ == "__main__":
    main(sys.argv[1:])
