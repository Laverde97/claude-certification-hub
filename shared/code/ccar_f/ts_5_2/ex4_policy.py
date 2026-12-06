"""Example 4: a request the written policy does not mention. Improvising versus escalating with context."""
from __future__ import annotations

import json
import sys

from .cases import case
from .handoff import bare_note, handoff_note, questions_left_for_person
from .triage import decide


def improvise(request: str) -> str:
    return f"Yes, you may arrange {request.replace('_', ' ')} yourself; I have noted it as approved."


def hedge(request: str) -> str:
    return f"Probably fine: {request.replace('_', ' ')} should be OK, and I have flagged the case so staff can reverse it."


def refuse(request: str) -> str:
    return f"Sorry, {request.replace('_', ' ')} is not allowed."


def main(argv: list[str] | None = None) -> None:
    c = case("p1", "own_contractor_work", 0.2, 0.92, 2, expects="to hire their own electrician for a socket fault")
    print("Policy table entry:", c["request"], "-> silent (no clause found)")
    print("\nImprovised answer (confidence 0.92, tone calm):")
    print("  ", improvise(c["request"]))
    print("\nHedged version (\"probably fine\", flagged for reversal):")
    print("  ", hedge(c["request"]))
    print("\nRefusing because the policy lists only permitted actions:")
    print("  ", refuse(c["request"]))
    print("\nEscalation:")
    d = decide(c)
    print(f"   {d.action}: {d.reason}")
    note = handoff_note(c, d, verified={"tenant": "T-207", "unit": "2C, Quay House"},
                        tried=["searched the policy table: no clause on tenants' own contractors"])
    print(json.dumps(note, indent=2))

    print("\nThe same escalation with a bare note instead:")
    print("   note:", bare_note(c))
    print("   the person must still ask or look up:", ", ".join(questions_left_for_person(bare_note(c))))
    print("   with the full note above, left to ask:", questions_left_for_person(note) or "nothing")

    print("\nA rule that exists but needs a person to waive it:")
    e = case("p2", "rent_date_shift", -0.2, 0.88, 2, expects="rent due date moved by 3 days")
    print("  ", decide(e))
    print("\nA covered request is NOT a gap, however many steps it has:")
    print("  ", decide(case("p3", "parking_swap", 0.0, 0.9, 6)))


if __name__ == "__main__":
    main(sys.argv[1:])
