"""Example 3 — one `**/*.test.tsx` rule against a CLAUDE.md in each directory that holds tests.

Run: python3 -m ccar_f.ts_3_3.ex3_compare
"""
from __future__ import annotations

import sys

from .compare import (BILLING_FILES, add_directory, billing_gaps, billing_tree, convention_files, coverage_gaps,
                      rename_package, list_test_files, build_tests_tree, unneeded_load)


def main(argv: list[str]) -> None:
    designs = {"rule": "one rule, paths **/*.test.tsx", "dirs": "a CLAUDE.md in every test directory"}
    print("== test conventions for test files spread across six directories")
    for key, label in designs.items():
        t = build_tests_tree(key)
        print(f"  {label}")
        print(f"      files that carry the conventions: {len(convention_files(t))}")
        print(f"      test files: {len(list_test_files(t))}, without the conventions in context: {len(coverage_gaps(t))}")
        print(f"      test-convention tokens loaded, summed over six edits of components (never a test): {unneeded_load(t)}")
    print("== a seventh directory, src/wishlist, appears with a component and a test")
    for key, label in designs.items():
        t = add_directory(build_tests_tree(key), "src/wishlist")
        print(f"  {label}: files to change {0 if key == 'rule' else 1}, gaps now {coverage_gaps(t)}")
    print("== the opposite case: conventions for everything inside one package")
    for key, label in {"rule": "a rule with paths packages/billing/**", "dirs": "a CLAUDE.md in packages/billing"}.items():
        t = billing_tree(key)
        print(f"  {label}")
        print(f"      files to maintain: 1, gaps among {len(BILLING_FILES)} files: {len(billing_gaps(t, 'packages/billing'))}")
        moved = rename_package(t, "packages/billing", "packages/payments")
        print(f"      after renaming the directory to packages/payments: gaps {len(billing_gaps(moved, 'packages/payments'))}")


if __name__ == "__main__":
    main(sys.argv[1:])
