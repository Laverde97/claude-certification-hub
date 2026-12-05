"""Made-up data for the TS 3.6 teaching model: a pull request, a findings schema and a test suite. Nothing here is real."""
from __future__ import annotations

# Lines changed by the pull request, per file (the only lines an inline comment can attach to).
DIFF_LINES: dict[str, tuple[int, ...]] = {
    "orders/refund.py": (12, 13, 14, 20, 21),
    "orders/export.py": (5, 6, 7, 30),
}

# JSON Schema subset used by the pipeline (type, required, properties, items, enum, minimum, minLength).
FINDINGS_SCHEMA: dict = {
    "type": "object",
    "required": ["findings"],
    "properties": {
        "findings": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["id", "path", "line", "severity", "body"],
                "properties": {
                    "id": {"type": "string", "minLength": 3},
                    "path": {"type": "string", "minLength": 1},
                    "line": {"type": "integer", "minimum": 1},
                    "severity": {"type": "string", "enum": ["high", "medium", "low"]},
                    "body": {"type": "string", "minLength": 10},
                },
            },
        }
    },
}

# What a model produced for the review (before the CLI checks it against the schema).
GOOD_FINDINGS = {
    "findings": [
        {"id": "refund-rounding", "path": "orders/refund.py", "line": 12, "severity": "high", "body": "The refund is rounded down per line, so the total can differ by a cent from the payment."},
        {"id": "export-null", "path": "orders/export.py", "line": 6, "severity": "medium", "body": "A missing customer name raises a TypeError; the export stops at the first such row."},
        {"id": "refund-auth", "path": "orders/refund.py", "line": 20, "severity": "high", "body": "The refund endpoint does not check that the caller owns the order."},
        {"id": "export-docstring", "path": "orders/export.py", "line": 2, "severity": "low", "body": "The module docstring still describes the old CSV layout."},
    ]
}
BAD_FINDINGS = {  # one severity outside the enum, one missing line: no valid structured output
    "findings": [
        {"id": "refund-rounding", "path": "orders/refund.py", "line": 12, "severity": "critical", "body": "The refund is rounded down per line, so the total can differ by a cent."},
        {"id": "export-null", "path": "orders/export.py", "severity": "medium", "body": "A missing customer name raises a TypeError in the export."},
    ]
}
PROSE_ONLY = "I reviewed the diff. The refund rounding looks wrong and the export has a null problem. Overall the change is risky."

STANDARDS = (  # what a project CLAUDE.md could say about tests (teaching text)
    "Tests use the make_order fixture, never hand-built dictionaries.",
    "A test must be able to fail for a reason a user would care about.",
    "No tests of getters, no assertions that a mock was called, no full-object snapshots.",
)
