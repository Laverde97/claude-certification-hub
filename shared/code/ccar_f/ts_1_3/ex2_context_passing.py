"""Example 2 — explicit context passing: complete findings, content separated from metadata.

Run: python3 -m ccar_f.ts_1_3.ex2_context_passing

The synthesis subagent sees only its prompt. Three handoffs of the same four findings:
  A. reference only   — "use the findings from the previous agents" (nothing is passed)
  B. prose summary    — the claims are passed, blended into one sentence, sources dropped
  C. structured       — complete findings as data: claim | doc_id | url | page
Only C lets the synthesis cite every claim.
"""
from __future__ import annotations

import sys

from .subagents import build_task, cited_claims, load_findings, prose_payload, structured_payload, synthesise


def main(argv: list[str]) -> None:
    findings = load_findings()
    handoffs = {
        "A reference only": "Use the findings from the previous agents.",
        "B prose summary": prose_payload(findings),
        "C structured": structured_payload(findings),
    }
    for name, payload in handoffs.items():
        # A carries no findings at all: there is nothing to synthesise (TS 1.2, Example 5, design B).
        answer = synthesise(payload) if name != "A reference only" else []
        print(f"[{name:<16}] claims received={len(answer)} cited={cited_claims(answer)}/{len(findings)}")
    task = build_task(
        goal="Explain how the city is adapting to extreme heat, for a council briefing.",
        quality_criteria=["cite doc_id and page (or url) for every claim", "flag claims supported by one source only"],
        scope="heat resilience only; ignore flooding",
        findings=findings,
        output="JSON list of {claim, doc_id, page} plus a list of gaps")
    print("[task] " + task.splitlines()[0])
    print(f"[task] carries {len(findings)} findings with metadata: {all(f.doc_id in task for f in findings)}")


if __name__ == "__main__":
    main(sys.argv[1:])
