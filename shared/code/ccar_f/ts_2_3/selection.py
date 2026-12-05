"""A deterministic stand-in for tool selection, to compare scoped and unscoped manifests.

The mock does not model how Claude chooses. It encodes one idea: when a tool outside the role is available
and fits the request on the surface, an agent may reach for it. Each Task lists the tools the agent "reaches
for first" (its preference order, a scripted assumption); selection returns the first one the manifest holds.
"""
from __future__ import annotations

from dataclasses import dataclass

from .catalog import ALL_TOOLS, BY_NAME, ROLE_MANIFESTS

# TEACHING ASSUMPTIONS, not measurements: an illustrative curve only.
ASSUMED_BASE_ERROR = 0.02
ASSUMED_PER_EXTRA_TOOL = 0.012


def illustrative_error_rate(n_tools: int) -> float:
    return round(min(0.6, ASSUMED_BASE_ERROR + ASSUMED_PER_EXTRA_TOOL * max(0, n_tools - 4)), 3)


@dataclass(frozen=True)
class Task:
    id: str
    role: str
    request: str
    prefers: tuple[str, ...]      # tools the agent reaches for first, in order (scripted)
    acceptable: tuple[str, ...]   # tools that are a correct choice for the role; empty = route via the coordinator


TASKS: tuple[Task, ...] = (
    Task("t1", "search_agent", "Find recent sources on the topic", ("web_search",), ("web_search",)),
    Task("t2", "search_agent", "Read the PDF report at an approved host", ("fetch_url", "load_document"), ("load_document",)),
    Task("t3", "synthesis_agent", "Merge the findings of three agents", ("merge_findings",), ("merge_findings",)),
    Task("t4", "synthesis_agent", "Confirm one statistic that has no source attached", ("web_search", "verify_fact"), ("verify_fact",)),
    Task("t5", "synthesis_agent", "Read the full PDF to find a quotation", ("fetch_url", "load_document"), ()),
    Task("t6", "document_agent", "Describe the incoming document", ("extract_metadata",), ("extract_metadata",)),
)


def select(task: Task, manifest: tuple[str, ...] | list[str]) -> str | None:
    for name in task.prefers:
        if name in manifest:
            return name
    return None


def classify(task: Task, chosen: str | None) -> str:
    """ok | misuse (a tool outside the role) | routed (no tool; goes to the coordinator) | wrong-tool."""
    if chosen is None:
        return "routed" if not task.acceptable else "stuck"
    if chosen in task.acceptable:
        return "ok"
    tool = BY_NAME[chosen]
    in_role = tool.home == task.role or task.role in tool.cross_role_for
    return "wrong-tool" if in_role else "misuse"


def run(manifest_for) -> list[tuple[Task, str | None, str]]:
    return [(t, (c := select(t, manifest_for(t.role))), classify(t, c)) for t in TASKS]


def scoped(role: str) -> tuple[str, ...]:
    return ROLE_MANIFESTS[role]


def unscoped(role: str) -> tuple[str, ...]:
    return ALL_TOOLS
