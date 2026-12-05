"""Deadline arithmetic for periodic batch submission. All values are hours."""
from __future__ import annotations

EXPIRY = 24  # a batch that has not finished by then expires


def worst_case(window: float, after: float, recovery: float = 0) -> float:
    """Longest time from the arrival of a document to its usable result.

    window: time between submissions (a document may just have missed one);
    after: your own work once results are available;
    recovery: time reserved for a second route when a request does not succeed.
    """
    return window + EXPIRY + after + recovery


def longest_window(deadline: float, after: float, recovery: float = 0) -> float | None:
    window = deadline - EXPIRY - after - recovery
    return window if window > 0 else None


def choose(waiting: bool, needs_tool_results: bool, deadline: float, after: float, recovery: float) -> tuple[str, str]:
    """Teaching rule for picking an API route."""
    if waiting:
        return "synchronous", "someone is waiting for the answer"
    if needs_tool_results:
        return "synchronous", "your code must run tools between turns"
    if longest_window(deadline, after, recovery) is None:
        return "synchronous", "the deadline leaves no room for a 24-hour batch"
    return "batch", "latency can be absorbed"
