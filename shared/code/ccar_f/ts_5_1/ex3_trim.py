"""Example 3: six lookups accumulate; trimming to the fields a task needs keeps the budget."""
from __future__ import annotations

import sys

from .records import clear_old, lookup, size, trim

BUDGET = 4000          # invented characters, a stand-in for a token allowance
CANCEL_FIELDS = ["id", "room", "status", "rate", "currency", "booked_on", "cancel_until"]


def main(argv: list[str] | None = None) -> None:
    raw, slim = [], []
    print("lookup  untrimmed total  trimmed total  (budget 4000 characters)")
    for n in range(1, 7):
        rec = lookup(n)
        raw.append(rec)
        slim.append(trim(rec, CANCEL_FIELDS))
        a, b = sum(map(size, raw)), sum(map(size, slim))
        print(f"{n:<7} {a:<16}{'  OVER' if a > BUDGET else '      '} {b}")

    print("\nOne record:", len(raw[0]), "fields ->", len(slim[0]), "fields")
    print("Kept:", slim[0])

    print("\nOver-trimming: the next question is about the check-in time")
    print("  check_in in trimmed record:", "check_in" in slim[0])
    needed = trim(lookup(1), CANCEL_FIELDS + ["check_in"])
    print("  keep list chosen from the questions the task asks:", list(needed))

    print("\nClearing old results instead (toy marker), keep 2 of 6")
    print(" ", clear_old(slim, 2)[:3])


if __name__ == "__main__":
    main(sys.argv[1:])
