"""Assembling several sub-reports into one input. Reports and findings are invented."""
from __future__ import annotations

REPORTS = [
    {"id": "R1", "topic": "berth capacity", "finding": "Berth capacity grew 6 % over the period.", "importance": 2},
    {"id": "R2", "topic": "crane downtime", "finding": "Crane downtime was steady.", "importance": 1},
    {"id": "R3", "topic": "customs queues", "finding": "Queue lengths fell after the new scanner.", "importance": 2},
    {"id": "R4", "topic": "dataset coverage", "finding": "The delay data stops before the strike, so no delay conclusion covers it.", "importance": 5},
    {"id": "R5", "topic": "truck waiting", "finding": "Truck waits rose at two gates.", "importance": 3},
    {"id": "R6", "topic": "rail transfers", "finding": "Rail transfers were stable.", "importance": 1},
]
DETAIL = " Supporting detail follows, with method notes, table descriptions and caveats. " * 5


def body(r: dict) -> str:
    return f'{r["finding"]}{DETAIL}'


def concatenate(reports: list[dict]) -> str:
    return "\n".join(body(r) for r in reports)


def structured(reports: list[dict], top: int = 2) -> str:
    ranked = sorted(reports, key=lambda r: -r["importance"])[:top]
    head = ["KEY FINDINGS (most important first)"] + [f'- {r["id"]}: {r["finding"]}' for r in ranked]
    sections = [f'## {r["id"]} {r["topic"]}\n{body(r)}' for r in reports]
    return "\n".join(head) + "\n\n" + "\n\n".join(sections)


def skim(text: str, width: int = 300) -> str:
    """ASSUMPTION for teaching: a reader that attends only to the start and the end of a long input."""
    return text[:width] + " ... " + text[-width:]
