"""Example 2 — rename to remove the overlap, then split a generic tool into purpose-specific ones.

Run: python3 -m ccar_f.ts_2_1.ex2_rename_and_split

V0 -> V1: analyze_content is renamed extract_web_results and its description now speaks only about web pages.
V1 -> V2: analyze_document becomes extract_data_points, summarize_content and
verify_claim_against_source, each with an input schema that states its contract.
"""
from __future__ import annotations

import json
import sys

from .catalog import V0, V1, V2, cases
from .router import check_contract, evaluate


def main(argv: list[str]) -> None:
    for label, tools, version in (("V0 two generic tools", V0, "v0"), ("V1 renamed", V1, "v1"), ("V2 split", V2, "v2")):
        result = evaluate(tools, cases(version))
        print(f"{label:22} {result['counts']}")
        if version == "v1":
            for query, expected, r in result["results"]:
                print(f"    {r.outcome(expected):9} {r.chosen:20} | {query[:48]}")

    by_name = {t.name: t for t in V1 + V2}
    print("\ncontracts (what each tool accepts):")
    generic = by_name["analyze_document"]
    print("  generic analyze_document, no task        ->", check_contract(generic, {"document_id": "d1"}) or "accepted")
    verify = by_name["verify_claim_against_source"]
    print("  verify_claim_against_source, no claim    ->", check_contract(verify, {"document_id": "d1"}))
    summarize = by_name["summarize_content"]
    print("  summarize_content, length='tiny'         ->", check_contract(summarize, {"document_id": "d1", "length": "tiny"}))
    print("  summarize_content, valid call            ->", check_contract(summarize, {"document_id": "d1", "length": "short"}) or "accepted")

    print("\nthe definition sent to the API for one tool (name, description, input_schema):")
    d = verify.definition()
    d["description"] = d["description"][:90] + "..."
    print(json.dumps(d, indent=2))


if __name__ == "__main__":
    main(sys.argv[1:])
