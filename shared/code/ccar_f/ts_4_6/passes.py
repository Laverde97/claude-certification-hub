"""Per-file passes, a consistency step and an integration pass, over planted verdicts.

No model reads the code. The verdicts in LOCAL are written by hand to stand for what
independent per-file passes might return, including one disagreement.
"""
from __future__ import annotations

FILES = {
    "entry.py": {"writes": {"started_at": "local time"}, "reads": {}},
    "tariff.py": {"writes": {"amount": "cents"}, "reads": {"started_at": "UTC"}},
    "receipt.py": {"writes": {}, "reads": {"amount": "cents"}},
    "refund.py": {"writes": {}, "reads": {"amount": "whole euros"}},
}

# file -> list of (pattern, verdict): what each per-file pass said about a construct it saw
LOCAL = {
    "entry.py": [("plate-written-to-log", "flag")],
    "tariff.py": [("float-for-money", "flag")],
    "receipt.py": [("plate-written-to-log", "accept")],
    "refund.py": [],
}


def plan(files: list[str]) -> list[tuple[str, str]]:
    return [("local", name) for name in files] + [("integration", "data passed between files")]


def conflicts(local: dict) -> dict[str, dict[str, list[str]]]:
    """Patterns flagged in one file and accepted in another."""
    seen: dict[str, dict[str, list[str]]] = {}
    for name, verdicts in local.items():
        for pattern, verdict in verdicts:
            seen.setdefault(pattern, {}).setdefault(verdict, []).append(name)
    return {p: v for p, v in seen.items() if len(v) > 1}


def data_flow(files: dict) -> list[tuple[str, str, str]]:
    """The integration pass input: (value, writer with its meaning, reader with its meaning)."""
    return [(key, f"{writer}: {meaning}", f"{reader}: {other['reads'][key]}")
            for writer, spec in files.items()
            for key, meaning in spec["writes"].items()
            for reader, other in files.items() if key in other["reads"]]


def mismatches(files: dict) -> list[tuple[str, str, str]]:
    return [(key, w, r) for key, w, r in data_flow(files)
            if w.split(": ", 1)[1] != r.split(": ", 1)[1]]
