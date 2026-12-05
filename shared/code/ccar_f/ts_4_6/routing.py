"""Routing verified findings. Verdicts, confidences and the labelled history are invented."""
from __future__ import annotations

FINDINGS = [
    {"id": "F1", "category": "bug", "severity": "high", "verdict": "confirmed", "confidence": "high"},
    {"id": "F2", "category": "bug", "severity": "low", "verdict": "confirmed", "confidence": "high"},
    {"id": "F3", "category": "security", "severity": "high", "verdict": "unsure", "confidence": "low"},
    {"id": "F4", "category": "bug", "severity": "low", "verdict": "rejected", "confidence": "high"},
    {"id": "F5", "category": "naming", "severity": "low", "verdict": "confirmed", "confidence": "high"},
]

# (category, stated confidence) -> (findings later judged correct, findings judged); confirmed findings only
HISTORY = {("bug", "high"): (47, 50), ("naming", "high"): (22, 40), ("security", "low"): (6, 20)}
MINIMUM_RATE = 0.9
MINIMUM_CASES = 30


def measured(category: str, confidence: str) -> tuple[float | None, int]:
    right, total = HISTORY.get((category, confidence), (0, 0))
    return (right / total if total else None), total


def naive(finding: dict) -> str:
    """Anti-pattern: believe the stated confidence and drop the rest."""
    return "post" if finding["confidence"] == "high" else "drop"


def route(finding: dict) -> str:
    rate, cases = measured(finding["category"], finding["confidence"])
    if finding["verdict"] == "rejected":
        return "log for audit"
    trusted = cases >= MINIMUM_CASES and rate >= MINIMUM_RATE
    if finding["verdict"] == "confirmed" and trusted:
        return "post"
    return "person, first" if finding["severity"] == "high" else "person, queue"
