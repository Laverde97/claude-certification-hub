"""Example 4 — a resource catalogue against exploratory tool calls, and community versus custom servers.

Run: python3 -m ccar_f.ts_2_4.ex4_resources_and_choice
"""
from __future__ import annotations

import sys

from . import decision, resources


def main(argv: list[str]) -> None:
    question = "open issues about checkout, with their owners"
    print(f"== question: {question}")
    explore = resources.IssueServer()
    found = resources.answer_by_exploring(explore, "checkout")
    print(f"  by exploring tools : {len(explore.calls)} calls -> {[i['id'] for i in found]}")
    catalogue = resources.IssueServer()
    found2 = resources.answer_from_catalogue(catalogue, "checkout")
    print(f"  from the catalogue : {len(catalogue.calls)} calls -> {[i['id'] for i in found2]}")
    print(f"  same answer: {found == found2}; catalogue listing size: {resources.catalogue_size()} characters")
    print(f"  calls: {catalogue.calls}")
    print("== templates and a bad URI")
    s = resources.IssueServer()
    print(f"  {s.resources_templates_list()}")
    print(f"  {s.resources_read('issues://ISS-999')}")
    print("== community or custom?")
    cases = {
        "tracker integration, server exists": dict(standard_integration=True, community_server_exists=True, team_specific_workflow=False),
        "standard integration, none found": dict(standard_integration=True, community_server_exists=False, team_specific_workflow=False),
        "release checklist unique to the team": dict(standard_integration=False, community_server_exists=False, team_specific_workflow=True),
    }
    for label, need in cases.items():
        d = decision.choose_server(need)
        print(f"  {label:38} -> {d['choice']}; checks={d['checks']}")


if __name__ == "__main__":
    main(sys.argv[1:])
