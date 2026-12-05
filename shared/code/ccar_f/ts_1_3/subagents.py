"""Configuring, invoking and spawning subagents: a teaching model of the Agent SDK concepts.

This module is NOT the Claude Agent SDK. It models the concepts the exam tests so they can
run offline and be tested deterministically:

  * `AgentDefinition` mirrors the SDK's fields `description`, `prompt`, `tools` and `model`
    (the real dataclass has more optional fields). Omitting `tools` means the subagent
    inherits every tool available to subagents.
  * `CoordinatorOptions.allowed_tools` follows the exam guide's model: the coordinator can
    spawn subagents only if its allowlist includes the spawning tool. The guide calls it
    "Task"; current Claude Code and the Agent SDK call it "Agent" (renamed in 2.1.63) and
    treat `allowed_tools` as pre-approval rather than a hard restriction (discrepancies
    X-01 and X-11).
  * `Finding` keeps content (the claim) separate from metadata (document, URL, page), so
    attribution survives every handoff.
  * `ParallelCoordinator` runs every spawning call of ONE coordinator response concurrently.
  * `SessionStore.resume(..., fork_session=True)` copies a session into a new id instead of
    continuing the original, like the SDK's `fork_session` option; in this model the original
    stays unchanged (the docs state that explicitly only for `/branch`; discrepancy X-12).
"""
from __future__ import annotations

import copy
import json
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Optional

from ..ts_1_2.orchestration import Coordinator

SPAWN_TOOLS = ("Agent", "Task")  # current name and the exam guide's name (X-01)
DATA = json.loads((Path(__file__).parent / "data" / "documents.json").read_text(encoding="utf-8"))
DOCUMENTS = DATA["documents"]


# --- Configuration ----------------------------------------------------------------------------
@dataclass
class AgentDefinition:
    description: str             # what the coordinator reads to decide when to delegate
    prompt: str                  # the subagent's own system prompt
    tools: Optional[list[str]] = None   # None = inherit every tool available to subagents
    model: Optional[str] = None  # alias ("sonnet", "opus", "haiku", ...), "inherit" or a full id


@dataclass
class CoordinatorOptions:
    allowed_tools: list[str]
    agents: dict[str, AgentDefinition] = field(default_factory=dict)

    def can_spawn(self) -> bool:
        """Guide model: spawning requires the spawning tool in the coordinator's allowlist."""
        return any(t in self.allowed_tools for t in SPAWN_TOOLS)


def effective_tools(defn: AgentDefinition, available: list[str]) -> list[str]:
    """Tools a subagent actually gets: its explicit list, or everything when `tools` is omitted."""
    return list(available) if defn.tools is None else [t for t in defn.tools if t in available]


def lint_agent(name: str, defn: AgentDefinition, available: list[str]) -> list[str]:
    """Design checks for one definition (least privilege, routable description, no hidden nesting)."""
    issues = []
    tools = effective_tools(defn, available)
    if defn.tools is None:
        issues.append(f"{name}: `tools` omitted, so it inherits all {len(available)} tools; list only what the role needs")
    if any(t in tools for t in SPAWN_TOOLS):
        issues.append(f"{name}: can spawn its own subagents; remove the spawning tool unless nesting is intended")
    if len(defn.description.split()) < 8:
        issues.append(f"{name}: description too vague for the coordinator to route on (say what it does, when, and what it returns)")
    return issues


# --- Context passing ----------------------------------------------------------------------------
@dataclass
class Finding:
    claim: str                   # content
    doc_id: str                  # metadata: which document
    url: str                     # metadata: where it lives
    page: Optional[int] = None   # metadata: where in the document


def load_findings() -> list[Finding]:
    return [Finding(f["claim"], f["doc_id"], DOCUMENTS[f["doc_id"]]["url"], f["page"]) for f in DATA["findings"]]


def structured_payload(findings: list[Finding]) -> str:
    """Content and metadata as separate fields: the receiving agent can cite each claim."""
    return json.dumps([asdict(f) for f in findings], ensure_ascii=False)


def prose_payload(findings: list[Finding]) -> str:
    """The anti-pattern: a prose summary that blends claims together and drops their sources."""
    return "Earlier research found that " + "; ".join(f.claim.rstrip(".").lower() for f in findings) + "."


def build_task(goal: str, quality_criteria: list[str], scope: str, findings: list[Finding], output: str) -> str:
    """A self-contained subagent prompt: goal, quality bar, scope, COMPLETE findings, output contract."""
    return "\n".join([
        f"Goal: {goal}",
        "Quality criteria:", *[f"- {c}" for c in quality_criteria],
        f"Scope: {scope}",
        f"Findings from earlier agents (complete, structured): {structured_payload(findings)}",
        f"Return: {output}",
    ])


def cited_claims(answer: list[dict]) -> int:
    """How many claims in a synthesis output still carry a resolvable document reference."""
    return sum(1 for c in answer if c.get("doc_id") in DOCUMENTS)


def synthesise(payload: str) -> list[dict]:
    """Deterministic stand-in for a synthesis subagent: it can cite only what the payload carries."""
    try:
        items = json.loads(payload)
    except json.JSONDecodeError:   # prose: the claims survive, the sources do not
        return [{"claim": part.strip(), "doc_id": None} for part in payload.split(";")]
    return [{"claim": i["claim"], "doc_id": i["doc_id"], "url": i["url"], "page": i["page"]} for i in items]


# --- Parallel spawning ----------------------------------------------------------------------------
class ParallelCoordinator(Coordinator):
    """Runs all delegations of one coordinator response concurrently; results keep call order."""

    def _delegate_all(self, calls):
        with ThreadPoolExecutor(max_workers=max(1, len(calls))) as pool:
            done = list(pool.map(self._execute, calls))     # concurrent execution
        self.trace.extend(event for _, event in done)      # trace recorded in call order: deterministic
        return [result for result, _ in done]


def wall_seconds(trace: list[dict], seconds: dict[str, float], parallel: bool) -> float:
    """Simulated elapsed time: per coordinator turn, the slowest call (parallel) or the sum (serial)."""
    total = 0.0
    for e in trace:
        if e["event"] == "plan":
            durations = [seconds.get(a, 0.0) for a in e["delegations"]]
            total += (max(durations) if parallel else sum(durations)) if durations else 0.0
    return total


# --- Sessions and forks ----------------------------------------------------------------------------
@dataclass
class SessionStore:
    sessions: dict[str, list[dict]] = field(default_factory=dict)
    _next: int = 1

    def create(self, first_message: str) -> str:
        sid = f"session-{self._next}"
        self._next += 1
        self.sessions[sid] = [{"role": "user", "content": first_message}]
        return sid

    def resume(self, sid: str, fork_session: bool = False) -> str:
        """Continue `sid`, or fork it: a new id with a copy of the history; the original is not continued."""
        if not fork_session:
            return sid
        new = f"session-{self._next}"
        self._next += 1
        self.sessions[new] = copy.deepcopy(self.sessions[sid])
        return new

    def append(self, sid: str, role: str, content: str) -> None:
        self.sessions[sid].append({"role": role, "content": content})
