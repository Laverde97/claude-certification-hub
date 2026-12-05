"""Example 1 — what a second attempt is given decides whether it can correct anything.

Run: python3 -m ccar_f.ts_4_4.ex1_followup
"""
from __future__ import annotations

import sys

from .checks import check
from .corpus import CORPUS, FIXABLE
from .extractor import build_followup, extract, first_attempt, render_followup


def second_attempt(doc_id: str, variant: str) -> dict:
    previous = first_attempt(doc_id)
    errors = check(previous)
    source = CORPUS[doc_id]["source"]
    request = {"same request again": None,
               "'that was wrong, try again'": build_followup(source, None, None),
               "document + errors": build_followup(source, None, errors),
               "document + failed extraction + errors": build_followup(source, previous, errors)}[variant]
    return extract(doc_id, request)


VARIANTS = ("same request again", "'that was wrong, try again'", "document + errors",
            "document + failed extraction + errors")


def main(argv: list[str]) -> None:
    print(f"== {len(FIXABLE)} documents whose first extraction fails a check")
    for doc_id in FIXABLE:
        for error in check(first_attempt(doc_id)):
            print(f"   {doc_id} [{error['code']}] {error['field']}: {error['message']}")
    print("== documents that pass after one more attempt (mock rules, not model behaviour)")
    for variant in VARIANTS:
        passed = sum(not check(second_attempt(d, variant)) for d in FIXABLE)
        print(f"   {variant}: {passed} of {len(FIXABLE)}")
    previous = first_attempt("A-02")
    print("== the follow-up message for A-02")
    print(render_followup(build_followup(CORPUS["A-02"]["source"], previous, check(previous))))


if __name__ == "__main__":
    main(sys.argv[1:])
