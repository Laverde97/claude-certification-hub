"""Example 1 — prompt chaining: a fixed multi-aspect review pipeline with gates.

Run: python3 -m ccar_f.ts_1_6.ex1_prompt_chain

The steps are known in advance, so the workflow is a fixed chain: analyse each file
individually, run a cross-file integration pass on the interface listing only (never the
full files; per-file findings and summaries go to the report), then compile a report.
Each step receives the previous step's output; a gate after step 1 stops the chain if a
file was not analysed.
"""
from __future__ import annotations

import sys

from .decomposition import FILES, file_summary, integration_pass, interface_listing, prompt_chain, review_per_file

PATHS = list(FILES)


def analyse(paths: list[str]) -> dict:
    local = review_per_file(paths)
    return {"paths": paths, "local": local, "summaries": [file_summary(p, local) for p in paths],
            "interfaces": interface_listing(paths)}


def all_files_analysed(expected: list[str]):
    def gate(out: dict):
        missing = [p for p in expected if p not in out["paths"]]
        return f"not analysed: {', '.join(missing)}" if missing else None
    return gate


def chain(paths: list[str], expected: list[str]) -> list:
    return prompt_chain([
        ("1 per-file analysis", analyse, all_files_analysed(expected)),
        ("2 cross-file integration", lambda s: {**s, "cross": integration_pass(s["interfaces"])}),
        ("3 report", lambda s: f"{len(s['local'])} local issues, {len(s['cross'])} cross-file issues"),
    ], paths)


def main(argv: list[str]) -> None:
    trail = chain(PATHS, PATHS)
    for name, value in trail:
        if isinstance(value, dict):
            value = {k: len(v) for k, v in value.items()}
        print(f"[step {name}] {value}")
    for issue in trail[1][1]["cross"]:
        print(f"[cross-file] {issue['file']}: {issue['kind']}")
    for name, value in chain(PATHS[:-1], PATHS)[-1:]:       # one file left out: the gate stops the chain
        print(f"[{name}] {value}")


if __name__ == "__main__":
    main(sys.argv[1:])
