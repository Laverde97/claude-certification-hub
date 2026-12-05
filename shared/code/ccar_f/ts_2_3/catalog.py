"""Tool catalogue, role manifests and an audit of a manifest (teaching model, no real tools).

Vocabulary used here:
  * home role: the role a tool was designed for ("none" marks a tool no role owns, which the audit reports only as generic).
  * cross-role tool: a tool deliberately placed in another role's manifest for one high-frequency need.
  * generic tool: a tool that accepts almost anything (for example a fetch of any URL).

Two numbers are TEACHING ASSUMPTIONS, not documented limits: MAX_ROLE_TOOLS and MAX_CROSS_ROLE.
"""
from __future__ import annotations

from dataclasses import dataclass

MAX_ROLE_TOOLS = 5     # assumption: a role manifest above this is flagged for review
MAX_CROSS_ROLE = 1     # assumption: at most one cross-role tool per role


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    home: str
    serves: tuple[str, ...]
    generic: bool = False
    cross_role_for: tuple[str, ...] = ()


CATALOGUE: tuple[Tool, ...] = (
    Tool("spawn_agent", "Start a subagent with a task and context.", "coordinator", ("delegate",)),
    Tool("escalate_to_human", "Hand the case to a person with a summary.", "coordinator", ("handoff",)),
    Tool("web_search", "Search the web and return result titles, URLs and snippets.", "search_agent", ("find_sources",)),
    Tool("fetch_url", "Fetch any URL and return its content.", "search_agent", ("read_page", "read_document"), generic=True),
    Tool("run_shell", "Run a shell command and return its output.", "none", ("anything",), generic=True),
    Tool("load_document", "Load a document (PDF, DOCX, TXT, MD) from an approved host; rejects other URLs.", "document_agent",
         ("read_document",), cross_role_for=("search_agent",)),
    Tool("extract_metadata", "Return the type, title and page count of a document.", "document_agent", ("describe_document",)),
    Tool("extract_tables", "Extract tables from a document of a known type.", "document_agent", ("read_tables",)),
    Tool("enrich_entities", "Link entities in a document using its type.", "document_agent", ("enrich",)),
    Tool("verify_fact", "Check ONE claim by id against the curated fact store.", "search_agent", ("check_claim",),
         cross_role_for=("synthesis_agent",)),
    Tool("merge_findings", "Combine findings from several agents into one structure.", "synthesis_agent", ("combine",)),
    Tool("format_citation", "Format a source as a citation.", "synthesis_agent", ("cite",)),
    Tool("write_report", "Write the final report from merged findings.", "synthesis_agent", ("draft",)),
)
BY_NAME = {t.name: t for t in CATALOGUE}

ROLE_MANIFESTS: dict[str, tuple[str, ...]] = {
    "coordinator": ("spawn_agent", "escalate_to_human"),
    "search_agent": ("web_search", "load_document"),
    "document_agent": ("load_document", "extract_metadata", "extract_tables", "enrich_entities"),
    "synthesis_agent": ("merge_findings", "format_citation", "write_report", "verify_fact"),
}
ALL_TOOLS: tuple[str, ...] = tuple(t.name for t in CATALOGUE)


def audit(role: str, manifest: tuple[str, ...] | list[str]) -> list[str]:
    """Findings for a role's manifest; an empty list means the manifest is scoped as designed."""
    findings: list[str] = []
    cross = 0
    for name in manifest:
        tool = BY_NAME[name]
        if tool.generic:
            findings.append(f"generic tool: {name} accepts almost any input")
        if tool.home not in (role, "none"):
            if role in tool.cross_role_for:
                cross += 1
            else:
                findings.append(f"out-of-role tool: {name} belongs to {tool.home}")
    if cross > MAX_CROSS_ROLE:
        findings.append(f"{cross} cross-role tools (assumed maximum {MAX_CROSS_ROLE})")
    if len(manifest) > MAX_ROLE_TOOLS:
        findings.append(f"{len(manifest)} tools (assumed maximum {MAX_ROLE_TOOLS})")
    return findings
