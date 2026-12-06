"""Example 3: a lookup with two matches. Choosing by heuristic versus asking for a discriminating field."""
from __future__ import annotations

import sys

from .directory import Calls
from .matches import discriminating_fields, narrow, pick_first, pick_newest_lease, question_disclosing, question_for, question_over_asking


def main(argv: list[str] | None = None) -> None:
    calls = Calls()
    found = calls.find_tenant("A. Mendoza")
    print(f"find_tenant('A. Mendoza') -> {len(found)} matches: " + "; ".join(f"{t['id']} {t['building']} {t['unit']}" for t in found))
    truth = "T-418"
    print(f"(the person writing is {truth}, which the agent does not know)\n")

    for name, pick in (("first match", pick_first), ("newest lease", pick_newest_lease)):
        chosen = pick(found)
        verdict = "right, by luck" if chosen["id"] == truth else "WRONG household"
        print(f"heuristic '{name}': {calls.book_repair(chosen, 'boiler fault')}  [{verdict}]")

    print("\nFields that tell the matches apart:", discriminating_fields(found))
    print("Agent asks:", question_for(found))
    narrowed = narrow(found, unit="12A")
    print(f"Customer answers '12A' -> {len(narrowed)} match")
    print(calls.book_repair(narrowed[0], "boiler fault"))

    print("\nOver-asking: demanding every field when one is enough")
    print("  ", question_over_asking(found))
    print(f"   the customer must find {len(discriminating_fields(found))} values; the task uses 1, and the other {len(discriminating_fields(found)) - 1} are collected for nothing")

    print("\nDisclosing the candidates in order to ask")
    print("  ", question_disclosing(found))
    print("   anyone who writes in as 'A. Mendoza' now learns two tenants' buildings and units, whoever they are")

    twins = [{"id": "x1", "unit": "5", "building": "Quay House", "lease": "L-1"},
             {"id": "x2", "unit": "5", "building": "Mill Court", "lease": "L-2"}]
    print("\nWhen the two share a unit number:", discriminating_fields(twins), "->", question_for(twins))
    clash = [{"id": "x1", "unit": "5", "building": "Quay House", "lease": "L-1"},
             {"id": "x2", "unit": "5", "building": "Quay House", "lease": "L-1"}]
    print("When no field differs:        ", discriminating_fields(clash), "->", question_for(clash))


if __name__ == "__main__":
    main(sys.argv[1:])
