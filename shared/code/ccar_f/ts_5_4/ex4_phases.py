"""Example 4: a second exploration phase, started with no brief, a vague one, a summary and a raw log."""
from __future__ import annotations

import sys

from .engine import consume_brief, phase_one, trace_area
from .world import ferry_world


def main(argv: list[str] | None = None) -> None:
    world = ferry_world()
    summary, transcript, survey_words = phase_one(world)
    print(f"Phase 1 (survey) read {survey_words} words in its own window. Its summary is {len(summary.split())} words:")
    for line in summary.splitlines():
        print(f"   {line}")
    briefs = {
        "no brief": "",
        "vague brief": "Earlier we looked at fares and bookings; they seem important.",
        "summary of phase 1": summary,
        "raw transcript of phase 1": transcript,
    }
    print("\nPhase 2: five subagents, one per area, each listing the files that mention the area's main class")
    reference = None
    for name, brief in briefs.items():
        traces = [trace_area(world, area, brief) for area in world.areas]
        found = {t.area: t.callers for t in traces}
        reference = reference or found
        print(f"   {name:<26} words read {sum(t.words_read for t in traces):>5}; discovery reads {sum(t.reads for t in traces)}; same findings: {found == reference}")
    print("\nFindings (identical in all four runs):")
    for area, callers in reference.items():
        print(f"   {area:<9} {', '.join(callers) if callers else 'no other file mentions it (a valid empty result)'}")


    print("\nPart B. A guess in the brief, labelled and unlabelled (the guess is false: the SMS gateway does not expire seat holds)")
    guess = "notify/sms.py::SmsGateway -- seat holds"
    fact = "bookings/holds.py::SeatHoldReaper -- seat holds"
    for name, brief in (("labelled", f"verified: {fact}\nsuspected: {guess}"), ("unlabelled", f"verified: {fact}\n{guess}")):
        statements = consume_brief(world, brief)
        false = [s for kind, s in statements if kind == "repeated as fact" and s == guess]
        print(f"   {name:<10} -> " + "; ".join(f"{kind}: {s.split(' -- ')[0].split('::')[1]}" for kind, s in statements))
        print(f"              false statements the final report will make: {len(false)}")

if __name__ == "__main__":
    main(sys.argv[1:])
