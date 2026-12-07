#!/usr/bin/env python3
"""X-29 triage report: which units and questions are touched by the guide's scope ambiguity.

The guide's out-of-scope section, as extracted from its text layer, contains a block of
entries that match thirteen of its own task-statement titles. This script lists the affected
units and questions from the repository data, so the effect can be recomputed at any time.
The mapping is a title-match made by the project, not an interpretation by the exam provider.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "shared" / "data" / "ccar-f"

# Project's own short labels -> task statements whose titles match (title-match only).
MAPPING: dict[str, list[str]] = {
    "MCP server connection and configuration": ["ts-2.4"],
    "Error results and propagation": ["ts-2.2", "ts-5.3"],
    "Escalation criteria": ["ts-5.2"],
    "CLAUDE.md and path-based rules": ["ts-3.1", "ts-3.3"],
    "Custom commands and skills": ["ts-3.2"],
    "Plan mode versus direct execution": ["ts-3.4"],
    "Iterative refinement": ["ts-3.5"],
    "Structured output with tools and schemas": ["ts-4.3"],
    "Few-shot prompting": ["ts-4.2"],
    "Batch processing": ["ts-4.5"],
    "Context window optimisation": ["ts-5.1"],
    "Human review and confidence": ["ts-5.5"],
    "Information provenance": ["ts-5.6"],
}
# Related but not a title match (listed for completeness, not counted as affected).
PARTIAL = ["ts-1.4", "ts-5.4"]


def affected() -> list[str]:
    return sorted({t for v in MAPPING.values() for t in v}, key=lambda s: [int(p) for p in s[3:].split(".")])


def report() -> dict:
    qs = json.loads((DATA / "questions.json").read_text(encoding="utf-8"))["questions"]
    aff = set(affected())
    hit = [q for q in qs if set(q["task_statement_ids"]) & aff]
    rest = [q for q in qs if q["simulator_eligible"] and not (set(q["task_statement_ids"]) & aff)]
    return {
        "affected_units": affected(),
        "questions_total": len(qs),
        "questions_in_affected_units": len(hit),
        "eligible_in_affected_units": sum(q["simulator_eligible"] for q in hit),
        "eligible_total": sum(q["simulator_eligible"] for q in qs),
        "eligible_outside_affected_by_scenario": dict(sorted(Counter(q["scenario_id"] for q in rest).items())),
        "affected_question_ids": [q["question_id"] for q in hit],
    }


def main() -> int:
    r = report()
    short = {k: v for k, v in r.items() if k != "affected_question_ids"}
    print(json.dumps(short, indent=2))
    if "--ids" in sys.argv:
        print(" ".join(r["affected_question_ids"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
