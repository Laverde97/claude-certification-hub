"""Example 3: a notes file, and the lossy /compact modelled as a summary with or without a focus."""
from __future__ import annotations

import sys

from .engine import cite_from_notes, explore, notes_entry, symbol_exists
from .world import ferry_world


def show(r) -> None:
    extra = f"; {r.note}" if r.note else ""
    print(f"   {r.label:<46} specific {r.specific} of 8; notes {r.notes_words:>4} words{extra}")


def main(argv: list[str] | None = None) -> None:
    world = ferry_world()
    print("A. Notes: write as you go, and read them back when the answers are needed")
    show(explore(world, label="no notes"))
    show(explore(world, notes="concise", read_notes=True, label="one line per finding, read back"))
    print()
    print("B. Anti-patterns with notes")
    show(explore(world, notes="concise", read_notes=False, label="one line per finding, never read back"))
    show(explore(world, notes="dump", read_notes=True, label="the whole file pasted into the notes"))
    print()
    print("C. Compaction (modelled: a pinned summary replaces the window) after the third question")
    show(explore(world, compact_after="Q3", label="compact, no focus"))
    show(explore(world, compact_after="Q3", focus=("holds", "calculator"), label="compact, focus on holds and calculator"))
    show(explore(world, notes="concise", read_notes=True, compact_after="Q3", label="compact, no focus, notes read back"))
    print("   a summary keeps what the focus names; notes outside the window keep everything that was written down")

    print()
    print("D. Anti-pattern: citing a notes entry after the code moved (a class was renamed after the entry was written)")
    entry = notes_entry(world, "bookings/holds.py::SeatHoldReaper")
    print(f"   entry as written: {entry}")
    now = ferry_world()
    now.files["bookings/holds.py"] = now.files["bookings/holds.py"].replace("SeatHoldReaper", "HoldExpiryJob")
    now.version = "r44"
    for check in (False, True):
        action, cited = cite_from_notes(now, entry, check)
        print(f"   revision check {'on ' if check else 'off'}: {action:<10} cites {cited}; the symbol exists in the code now: {symbol_exists(now, cited)}")
    print("   without the check the design note names a class that is gone; the check costs one comparison and sends the agent back to the file")

if __name__ == "__main__":
    main(sys.argv[1:])
