"""One path rule against per-directory CLAUDE.md files, built on the loader of rules.py.

TEACHING MODEL of a design comparison, not a Claude Code feature. It reuses the documented loading behaviour (a path-scoped rule
loads when Claude touches a matching file; a subdirectory CLAUDE.md loads when Claude touches a file in that directory) and counts
what each design costs to maintain and where it fails to cover. The coverage test is "edit the file in a fresh session and check
that the convention text is in context".
"""
from __future__ import annotations

from .fixtures import BILLING_TEXT, TEST_DIRS, TEST_MARKER, TEST_RULE_TEXT
from .rules import Session

RULE_FILE = ".claude/rules/tsx-tests.md"


def _component_files(dirs: list[str]) -> dict[str, str]:
    files: dict[str, str] = {}
    for d in dirs:
        name = d.split("/")[-1].capitalize()
        files[f"{d}/{name}.tsx"] = "export const X = () => null;\n"
        files[f"{d}/{name}.test.tsx"] = "test('renders', () => {});\n"
    return files


def build_tests_tree(design: str, dirs: list[str] | None = None) -> dict[str, str]:
    """design 'rule': one rule with `**/*.test.tsx`; design 'dirs': a CLAUDE.md with the same text in each directory that existed."""
    dirs = TEST_DIRS if dirs is None else dirs
    files = {"CLAUDE.md": "# Shop\n- Run tests with make test.\n"}
    files.update(_component_files(dirs))
    if design == "rule":
        files[RULE_FILE] = "---\npaths:\n  - \"**/*.test.tsx\"\n---\n" + TEST_RULE_TEXT
    else:
        for d in dirs:
            files[f"{d}/CLAUDE.md"] = TEST_RULE_TEXT
    return files


def add_directory(files: dict[str, str], new_dir: str) -> dict[str, str]:
    """A new directory appears with a component and a test, and nobody touches any configuration."""
    out = dict(files)
    out.update(_component_files([new_dir]))
    return out


def list_test_files(files: dict[str, str]) -> list[str]:
    return sorted(p for p in files if p.endswith(".test.tsx"))


def convention_files(files: dict[str, str]) -> list[str]:
    """Files that carry the test conventions: what has to be kept in step when a convention changes."""
    return sorted(p for p, t in files.items() if TEST_MARKER in t)


def covered(files: dict[str, str], path: str, marker: str = TEST_MARKER) -> bool:
    s = Session(files)
    s.launch()
    s.touch("edit", path)
    return s.has_text(marker)


def coverage_gaps(files: dict[str, str]) -> list[str]:
    return [p for p in list_test_files(files) if not covered(files, p)]


def unneeded_load(files: dict[str, str]) -> int:
    """Tokens of test conventions loaded when Claude edits only components, never a test."""
    total = 0
    for p in sorted(files):
        if p.endswith(".tsx") and not p.endswith(".test.tsx"):
            s = Session(files)
            s.launch()
            s.touch("edit", p)
            total += sum(x.tokens for x in s.loaded if x.path != "CLAUDE.md" and TEST_MARKER in (s.rules[x.path].body if x.path in s.rules else files[x.path]))
    return total


# ---- the opposite case: conventions that belong to one package ---------------------------------------------------------------
BILLING_FILES = ["packages/billing/ledger.py", "packages/billing/money.py", "packages/billing/reports/monthly.py"]
BILLING_MARKER = "Amounts are integer cents"


def billing_tree(design: str) -> dict[str, str]:
    files = {"CLAUDE.md": "# Shop\n- Run tests with make test.\n"}
    files.update({p: "pass\n" for p in BILLING_FILES})
    if design == "rule":
        files[".claude/rules/billing.md"] = "---\npaths:\n  - \"packages/billing/**\"\n---\n" + BILLING_TEXT
    else:
        files["packages/billing/CLAUDE.md"] = BILLING_TEXT
    return files


def rename_package(files: dict[str, str], old: str, new: str) -> dict[str, str]:
    """git mv of a directory: every file under it moves; nothing else changes (a rule file's glob is not rewritten)."""
    return {(new + p[len(old):] if p.startswith(old + "/") else p): t for p, t in files.items()}


def billing_gaps(files: dict[str, str], prefix: str) -> list[str]:
    return [p for p in sorted(files) if p.startswith(prefix + "/") and not p.endswith("CLAUDE.md")
            and not covered(files, p, BILLING_MARKER)]
