"""Example 6: the same engine on another job, reading nightly job logs of a warehouse."""
from __future__ import annotations

import sys

from .engine import explore
from .world import warehouse_world


def main(argv: list[str] | None = None) -> None:
    world = warehouse_world()
    print(f"{world.name}: {len(world.files)} log files, {len(world.questions)} questions, window of 450 words")
    runs = [
        explore(world, limit=450, label="read everything in the main window"),
        explore(world, limit=450, delegate=True, label="one subagent per question"),
        explore(world, limit=450, notes="concise", read_notes=True, label="notes written and read back"),
    ]
    for r in runs:
        print(f"   {r.label:<38} specific {r.specific} of {len(r.answers)}; main window peak {r.main_demand:>4}; read in subagents {r.subagent_words:>4}")
    print("   first run, the answers that turned generic:")
    for qid, kind, text in runs[0].answers:
        if kind == "generic":
            print(f"      {qid}: {text}")
    print("No engine code changed: only the files, the questions and the window size.")


if __name__ == "__main__":
    main(sys.argv[1:])
