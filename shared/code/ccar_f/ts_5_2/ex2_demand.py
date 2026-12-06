"""Example 2: an explicit demand, a frustrated customer who stays, and one who repeats the preference."""
from __future__ import annotations

import sys

from .cases import case
from .directory import Calls
from .triage import decide, investigate_first, menu_offer, reply


def main(argv: list[str] | None = None) -> None:
    firm = case("d1", "repair_in_unit", 0.0, 0.9, 2, human="firm")
    calls = Calls()
    late = investigate_first(firm, calls)
    print("A. Customer asks for a person outright")
    print(f"   investigate first : {len(calls.log)} backend calls, then -> {late.action}")
    now = decide(firm)
    print(f"   honour at once    : 0 backend calls, -> {now.action} ({now.reason})")
    print(f"   reply             : {reply(now)}")

    soft = case("d2", "repair_in_unit", -0.7, 0.8, 2, human="soft")
    print("\nB. Frustrated, would rather speak to someone, and the request is covered")
    first = decide(soft)
    print(f"   turn 1: {first.action:<9}| {reply(first, frustrated=True)}")
    second = decide(soft, offered_before=True)
    print(f"   turn 2 (customer repeats the preference): {second.action} ({second.reason})")

    blocked = case("d3", "own_contractor_work", -0.7, 0.8, 2, human="soft")
    print("\nC. Same wish, but the request is outside what the agent can settle")
    third = decide(blocked)
    print(f"   turn 1: {third.action} ({third.reason}); offering a fix it cannot give would be empty")

    print("\nD. The failure of ignoring what was already offered (no state kept between turns)")
    for turn in (1, 2, 3):
        print(f"   turn {turn}: {decide(soft).action:<9} | {reply(decide(soft), frustrated=True)}")
    print("   fixed: the same customer, with the offer remembered, reaches a person at turn 2 (see B)")

    print("\nE. The failure of turning the offer into a menu (customer only complained)")
    print(f"   agent: {menu_offer(decide(soft))}")
    print("   customer: \"The fix, obviously.\"   -> fix applied at turn 2 (an extra turn); the offer in B applies it at turn 1")
    print("   and a customer who only vented has been invited to ask for a person")


if __name__ == "__main__":
    main(sys.argv[1:])
