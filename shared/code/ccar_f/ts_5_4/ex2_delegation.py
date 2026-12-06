"""Example 2: delegating questions to subagents, and three ways to get it wrong."""
from __future__ import annotations

import sys

from .engine import explore, run_subagent, run_subagent_batch
from .world import ferry_world


def main(argv: list[str] | None = None) -> None:
    world = ferry_world()
    direct = explore(world, label="direct")
    bounded = explore(world, delegate=True, label="delegated, one-line reports")
    print("A. The same eight questions, main window of 700 words")
    for r in (direct, bounded):
        total = r.read_words + r.subagent_words
        print(f"   {r.label:<28} specific {r.specific} of 8; main window demand {r.main_demand:>4}; read in the main window {r.read_words:>4}; read in subagent windows {r.subagent_words:>4}; total read {total}")
    print("   the total read barely changes: delegation moves the reading out of the main window, it does not remove it\n")

    print("B. Anti-pattern: the subagent returns everything it read")
    dump = explore(world, delegate=True, unbounded=True, label="delegated, transcript returned")
    print(f"   specific {dump.specific} of 8; main window demand {dump.main_demand}; items dropped {dump.dropped}")
    sample = run_subagent(world, world.questions[1], unbounded=True)
    print(f"   one report is {len(sample.text.split())} words long, against {len(run_subagent(world, world.questions[1]).text.split())} for a one-line report")
    print("   the isolation is gone: the main window receives the same volume as if it had read the files itself\n")

    print("C. Anti-pattern: a prompt that assumes the subagent saw the conversation")
    rep = run_subagent(world, world.questions[1], tell_what_to_find=False)
    print(f"   report: {rep.text}")
    ok = run_subagent(world, world.questions[1])
    print(f"   with the question and the output format in the prompt: {ok.text}")
    print("   only the prompt crosses into a fresh subagent window; whatever the parent knows must be written in it\n")

    print("D. Anti-pattern: one subagent asked all the questions in turn (its own window is 700 words too)")
    for size in (8, 4, 2, 1):
        groups = [world.questions[i:i + size] for i in range(0, 8, size)]
        results = [run_subagent_batch(world, g) for g in groups]
        print(f"   {len(groups)} subagent(s) with {size} question(s) each: specific {sum(r[0] for r in results)} of 8")
    print("   a subagent's window fills like the parent's: give each narrow question its own subagent, or a group small enough to fit")


if __name__ == "__main__":
    main(sys.argv[1:])
