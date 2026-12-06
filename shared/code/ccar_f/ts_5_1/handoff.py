"""Subagent outputs for a downstream synthesiser with a small budget. All values are invented."""
from __future__ import annotations

import json

VERBOSE = [
    {"agent": "web", "text": "I searched widely and found that vessels wait about 31 hours on average. "
                            "First I looked at several sites, then compared them, then reasoned about reliability..." + " (reasoning)" * 25},
    {"agent": "docs", "text": "Reading the report, the average wait is 44 hours. I considered whether this matches "
                              "other numbers and decided to report it..." + " (reasoning)" * 25},
]

STRUCTURED = [
    {"claim": "average vessel wait", "value": 31, "unit": "hours", "relevance": 0.9,
     "source": "port authority bulletin, table 2", "data_year": 2022, "method": "median of 1,840 calls"},
    {"claim": "average vessel wait", "value": 44, "unit": "hours", "relevance": 0.9,
     "source": "terminal operator annual report, p. 12", "data_year": 2024, "method": "mean of 2,310 calls"},
    {"claim": "gate opening hours", "value": 16, "unit": "hours", "relevance": 0.2,
     "source": "terminal website", "data_year": 2024, "method": "published schedule"},
]


def size(obj) -> int:
    return len(json.dumps(obj, separators=(",", ":")))


def compare(a: dict, b: dict) -> str:
    if a["value"] == b["value"]:
        return "agree"
    differences = [k for k in ("data_year", "method") if a.get(k) != b.get(k)]
    if not differences:
        return "conflict: same year and method, different values; needs a decision"
    return "differ, but explained by " + " and ".join(differences) + "; not a contradiction"


def compare_without_metadata(a: dict, b: dict) -> str:
    return "agree" if a["value"] == b["value"] else "conflict: values differ and nothing says why"


def fit(items: list[dict], budget: int) -> list[dict]:
    """Keep the most relevant items that fit the downstream character budget."""
    kept, used = [], 0
    for item in sorted(items, key=lambda i: -i["relevance"]):
        if used + size(item) <= budget:
            kept.append(item)
            used += size(item)
    return kept
