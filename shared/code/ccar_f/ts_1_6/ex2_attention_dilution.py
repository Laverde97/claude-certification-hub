"""Example 2 — one pass over a large review vs per-file passes plus an integration pass.

Run: python3 -m ccar_f.ts_1_6.ex2_attention_dilution

The single pass reviews 2,200 lines at once. With the simplified attention budget used in
this unit (1,200 lines examined in depth per pass), issues late in the review are missed,
and interface mismatches between files are not looked for at all. Per-file passes keep each
file within the budget; a separate integration pass looks only at interfaces.
"""
from __future__ import annotations

import sys

from .decomposition import ATTENTION_LINES, FILES, integration_pass, interface_listing, local_issues, review_per_file, review_single_pass

PATHS = list(FILES)


def main(argv: list[str]) -> None:
    total_local = sum(len(local_issues(p)) for p in PATHS)
    cross = integration_pass(interface_listing(PATHS))
    total_cross = len(cross)
    lines = sum(FILES[p]["lines"] for p in PATHS)
    print(f"[review] {len(PATHS)} files, {lines} lines; attention budget per pass = {ATTENTION_LINES} lines (assumption)")
    single = review_single_pass(PATHS)
    single_pass_steps = {"local review": True, "interface comparison": False}   # what a single pass does
    single_cross = integration_pass(interface_listing(PATHS)) if single_pass_steps["interface comparison"] else []
    print(f"[single pass        ] local issues found {len(single)}/{total_local}, cross-file {len(single_cross)}/{total_cross}")
    per_file = review_per_file(PATHS)
    print(f"[per-file + integr. ] local issues found {len(per_file)}/{total_local}, "
          f"cross-file {len(cross)}/{total_cross}")
    missed = [f"{i['file']}:{i['line']}" for i in local_issues_all() if i not in single]
    print(f"[missed by single pass] {', '.join(missed)}")


def local_issues_all() -> list[dict]:
    return [i for p in PATHS for i in local_issues(p)]


if __name__ == "__main__":
    main(sys.argv[1:])
