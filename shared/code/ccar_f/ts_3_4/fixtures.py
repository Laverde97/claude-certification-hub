"""Made-up change requests, tasks and phases for the TS 3.4 teaching model.

Every number here is a TEACHING CHOICE, not a measurement and not a statement about Claude Code. The guide names the criteria
(large-scale change, several valid approaches, architectural decisions, many files; a library migration of 45+ files is its example);
the current documentation gives no file-count or complexity threshold.
"""
from __future__ import annotations

# A change request described by the signals the classifier reads.
REQUESTS: list[dict] = [
    {"id": "r1", "text": "Fix the null error at line 88 of checkout.py (stack trace attached)",
     "files": 1, "approaches": 1, "architectural": False, "scope_clear": True, "stack_trace": True},
    {"id": "r2", "text": "Reject invoice dates later than today (one check in one function)",
     "files": 1, "approaches": 1, "architectural": False, "scope_clear": True, "stack_trace": False},
    {"id": "r3", "text": "Rename a helper that three modules import",
     "files": 3, "approaches": 1, "architectural": False, "scope_clear": True, "stack_trace": False},
    {"id": "r4", "text": "Migrate the logging library across the codebase (47 files)",
     "files": 47, "approaches": 2, "architectural": False, "scope_clear": True, "stack_trace": False},
    {"id": "r5", "text": "Choose between webhooks and polling for the payment integration",
     "files": 6, "approaches": 2, "architectural": True, "scope_clear": False, "stack_trace": False},
    {"id": "r6", "text": "Split the order platform into separately deployed services",
     "files": 120, "approaches": 3, "architectural": True, "scope_clear": False, "stack_trace": False},
    {"id": "r7", "text": "Make the export faster (no profile, no trace, no target)",
     "files": 4, "approaches": 2, "architectural": False, "scope_clear": False, "stack_trace": False},
    {"id": "r8", "text": "Replace one deprecated call with the same one-line substitution in 15 files",
     "files": 15, "approaches": 1, "architectural": False, "scope_clear": True, "stack_trace": False},
    {"id": "r9", "text": "Migrate the payment SDK in 45 files; one failing call has a stack trace, the design for the other call sites is open",
     "files": 45, "approaches": 2, "architectural": False, "scope_clear": False, "stack_trace": True},
]

# Tasks for the rework cost model: (id, text, files, estimated probability that the first approach is wrong).
TASKS: list[tuple[str, str, int, float]] = [
    ("t1", "Reject future invoice dates (one check)", 1, 0.02),
    ("t2", "Fix a bug from a stack trace", 1, 0.05),
    ("t3", "Rename a helper in three modules", 3, 0.10),
    ("t4", "Migrate a library across 45 files, two designs possible", 45, 0.50),
    ("t5", "Break the order platform into deployable services", 120, 0.70),
]

# Phases of a multi-phase task for the context-budget simulator: (name, tokens added to the main context if done inline).
PHASES: list[tuple[str, int]] = [
    ("discovery: read 40 files and the search results", 84_000),
    ("design: decide the approach", 8_000),
    ("implementation: edits and their results", 30_000),
    ("verification: test output", 15_000),
]
STARTUP_TOKENS = 6_000        # instructions, memory and the first request already in the main context
WINDOW_TOKENS = 100_000       # the window of the model, a teaching number
SUMMARY_TOKENS = 2_500        # what a good Explore summary costs
DELEGATION_PROMPT_TOKENS = 500

# A migration seen by the combined workflow: file groups discovered by the Explore subagent.
MIGRATION_GROUPS: list[tuple[str, int, str]] = [
    ("api handlers", 12, "same call shape, mechanical"),
    ("background jobs", 9, "log inside retry loops, check carefully"),
    ("shared utilities", 6, "wrapped by a helper, change the helper"),
    ("tests", 20, "assert on log text, update the assertions"),
]
