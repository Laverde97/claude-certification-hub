"""A small hub-and-spoke runtime built on the TS 1.1 agentic loop (mock mode by default).

Concepts made concrete:
  * A **subagent** is an agentic loop with its *own* system prompt, tools and conversation.
    It starts from a fresh `messages` list containing only the task the coordinator wrote:
    it does NOT inherit the coordinator's history. Anything it needs must be in that task.
  * The **coordinator** is also an agentic loop. Its "tools" are the subagents: one
    `delegate_<name>` tool per subagent. Every request to a subagent and every result
    flows through the coordinator (hub-and-spoke), which is what makes routing,
    error handling and observability consistent.
  * Subagents return **structured** results (claims with source ids and dates, coverage
    gaps, errors) instead of prose, so metadata survives aggregation.

In the Claude Agent SDK the same pattern uses subagent definitions (description, prompt,
tools) invoked through the Agent tool (named "Task" in the exam guide; see discrepancy X-01).
This module re-creates the mechanics with the Messages-API loop so every step is visible.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Optional

from ..ts_1_1.mock_client import MOCK_MODEL, MockAnthropic, TextBlock, ToolUseBlock, Turn

CORPUS = json.loads((Path(__file__).parent / "data" / "corpus.json").read_text(encoding="utf-8"))["sources"]


class SubagentError(Exception):
    """A failure the subagent could not resolve locally (reported to the coordinator)."""

    def __init__(self, failure: str, attempted: str, partial: Optional[list] = None):
        super().__init__(failure)
        self.failure, self.attempted, self.partial = failure, attempted, partial or []


# --- Subagent tools (synthetic) ----------------------------------------------------------
def search_corpus(topic: str) -> list[dict]:
    """Return sources about a topic (empty list = valid 'no matches', not an error)."""
    return [s for s in CORPUS.values() if s["topic"] == topic]


SUBAGENT_TOOLS = {
    "search_corpus": {
        "definition": {"name": "search_corpus", "description": "Search the research corpus by topic slug.",
                       "input_schema": {"type": "object", "properties": {"topic": {"type": "string"}},
                                        "required": ["topic"], "additionalProperties": False}},
        "run": search_corpus,
    }
}


@dataclass
class Subagent:
    name: str
    description: str          # what the coordinator reads when deciding whom to call
    system: str
    tools: tuple[str, ...]    # least privilege: only the tools this role needs
    script_for: Callable[[str], list[Turn]]  # mock mode: scripted decisions for a given task
    fail_with: Optional[str] = None          # test hook: simulate an unrecoverable failure
    fail_after_tool: Optional[str] = None    # test hook: fail AFTER a tool ran (partial results exist)
    max_turns: int = 8                       # safeguard for the subagent's own loop
    last_requests: list = field(default_factory=list, repr=False)  # what the model actually received

    def definition(self) -> dict:
        return {"name": f"delegate_{self.name}", "description": self.description,
                "input_schema": {"type": "object", "properties": {"task": {"type": "string",
                                 "description": "Self-contained instructions, including every finding the subagent needs."}},
                                 "required": ["task"], "additionalProperties": False}}

    def run(self, task: str, client: Any = None) -> dict:
        """Run the subagent's own loop on a FRESH context that contains only `task`."""
        if self.fail_with:  # simulated failure before any work: there are no partial results
            raise SubagentError(self.fail_with, attempted=task)
        client = client or MockAnthropic(self.script_for(task))
        self.last_requests = client.requests
        messages: list[dict] = [{"role": "user", "content": task}]  # isolated context
        defs = [SUBAGENT_TOOLS[t]["definition"] for t in self.tools]
        for _ in range(self.max_turns):
            r = client.messages.create(model=MOCK_MODEL, max_tokens=8000, system=self.system,
                                       tools=defs, messages=messages)
            messages.append({"role": "assistant", "content": r.content})
            if r.stop_reason == "end_turn":
                text = "".join(b.text for b in r.content if b.type == "text")
                try:
                    result = json.loads(text)      # structured output contract
                except json.JSONDecodeError:
                    raise SubagentError("answer was not valid JSON", attempted=task) from None
                result["_context_messages"] = len(messages)  # observability only; stripped by the hub
                return result
            if r.stop_reason != "tool_use":
                raise SubagentError(f"unexpected stop_reason {r.stop_reason}", attempted=task)
            results = []
            for b in r.content:
                if b.type != "tool_use":
                    continue
                if b.name not in self.tools:   # least privilege: a tool outside this role is an error
                    raise SubagentError(f"tool {b.name} is not available to {self.name}", attempted=task)
                out = SUBAGENT_TOOLS[b.name]["run"](**b.input)
                if self.fail_after_tool:   # e.g. timeout while analysing: report what was already found
                    raise SubagentError(self.fail_after_tool, attempted=task, partial=out)
                results.append({"type": "tool_result", "tool_use_id": b.id, "content": json.dumps(out)})
            messages.append({"role": "user", "content": results})
        raise SubagentError(f"turn limit ({self.max_turns}) reached", attempted=task)


# --- Scripted subagent behaviour (mock mode) ----------------------------------------------
def search_script(topic: str) -> Callable[[str], list[Turn]]:
    """A search subagent that looks up one topic and reports structured claims."""
    def script(task: str) -> list[Turn]:
        found = search_corpus(topic)
        claims = [{"claim": f"{s['title']} reports AI adoption in {topic}.", "source_id": s["source_id"],
                   "date": s["date"]} for s in found]
        report = {"findings": claims, "gaps": [] if found else [f"no sources found for {topic}"]}
        return [Turn([ToolUseBlock(f"toolu_s_{topic}", "search_corpus", {"topic": topic})], "tool_use"),
                Turn([TextBlock(json.dumps(report))], "end_turn")]
    return script


FINDINGS_MARKER = "FINDINGS_JSON:"


def findings_task(instruction: str, findings: list[dict]) -> str:
    """Build a self-contained task: the instruction plus the findings, as structured data."""
    return f"{instruction}\n{FINDINGS_MARKER}{json.dumps(findings)}"


def synthesis_script(required: list[str]) -> Callable[[str], list[Turn]]:
    """A synthesis subagent that can only use the findings written into its task.

    It cannot see the coordinator's history (context isolation), so if the task does not
    carry the findings, it has nothing to synthesise and says so.
    """
    def script(task: str) -> list[Turn]:
        findings = json.loads(task.split(FINDINGS_MARKER, 1)[1]) if FINDINGS_MARKER in task else []
        covered = sorted({CORPUS[f["source_id"]]["topic"] for f in findings if f.get("source_id") in CORPUS})
        missing = [t for t in required if t not in covered]
        report = {
            "findings": [{"claim": f"Synthesis of {len(findings)} findings across: {', '.join(covered) or 'none'}.",
                          "source_ids": sorted({f["source_id"] for f in findings}), "date": None}],
            "gaps": ([f"no findings for {t}" for t in missing] if findings
                     else ["no findings were provided in my task; I cannot see the coordinator's context"]),
        }
        return [Turn([TextBlock(json.dumps(report))], "end_turn")]
    return script


# --- Coordinator ------------------------------------------------------------------------------
@dataclass
class Coordinator:
    subagents: dict[str, Subagent]
    system: str = ("You coordinate research subagents. Decompose the question, delegate with "
                   "self-contained tasks, aggregate structured findings and report coverage gaps.")
    trace: list[dict] = field(default_factory=list)
    last_requests: list = field(default_factory=list, repr=False)

    def _execute(self, block) -> tuple[dict, dict]:
        """Run one delegation; return (tool_result for the model, trace event)."""
        name = block.name.removeprefix("delegate_")
        agent = self.subagents[name]
        base = {"type": "tool_result", "tool_use_id": block.id}
        try:
            result = agent.run(block.input["task"])
            context_messages = result.pop("_context_messages")  # keep internals out of the model's context
            event = {"event": "delegate", "agent": name, "status": "ok",
                     "findings": len(result["findings"]), "gaps": len(result["gaps"]),
                     "subagent_context_messages": context_messages}
            return {**base, "content": json.dumps(result)}, event
        except SubagentError as e:   # structured error context, never a silent empty success
            event = {"event": "delegate", "agent": name, "status": "error", "failure": e.failure}
            return {**base, "is_error": True, "content": json.dumps(
                {"failure": e.failure, "attempted": e.attempted, "partial_results": e.partial,
                 "suggestion": "retry later or proceed and annotate the gap"})}, event

    def _delegate(self, block) -> dict:
        result, event = self._execute(block)
        self.trace.append(event)
        return result

    def _delegate_all(self, calls) -> list[dict]:
        """All delegations of one response, results in call order (serial here; see TS 1.3)."""
        return [self._delegate(c) for c in calls]

    def run(self, question: str, script: list, max_calls: int = 12) -> dict:
        """`script` holds Turns or Decide(fn) items: fn sees the coordinator's history (mock mode)."""
        client = MockAnthropic(list(script))
        self.last_requests = client.requests
        messages: list[dict] = [{"role": "user", "content": question}]
        tools = [a.definition() for a in self.subagents.values()]
        for _ in range(max_calls):  # safeguard only; normal termination is end_turn
            nxt = client.turns_used
            if nxt < len(client.script) and isinstance(client.script[nxt], Decide):
                client.script[nxt] = client.script[nxt].fn(messages)  # decision computed from received results
            r = client.messages.create(model=MOCK_MODEL, max_tokens=16000, system=self.system,
                                       tools=tools, messages=messages)
            messages.append({"role": "assistant", "content": r.content})
            if r.stop_reason == "end_turn":
                return {"status": "completed", "answer": "".join(b.text for b in r.content if b.type == "text"),
                        "coordinator_context_messages": len(messages), "trace": self.trace}
            if r.stop_reason != "tool_use":  # max_tokens, refusal, ...: never treat as tool calls
                return {"status": "needs_human", "stop_reason": r.stop_reason, "answer": None, "trace": self.trace}
            calls = [b for b in r.content if b.type == "tool_use"]
            self.trace.append({"event": "plan", "delegations": [c.name.removeprefix("delegate_") for c in calls]})
            messages.append({"role": "user", "content": self._delegate_all(calls)})
        return {"status": "needs_human", "answer": None, "trace": self.trace}


def delegate(id_: str, agent: str, task: str) -> ToolUseBlock:
    return ToolUseBlock(id_, f"delegate_{agent}", {"task": task})


@dataclass
class Decide:
    """Mock-mode coordinator decision computed from the coordinator's own history.

    A real model reads the tool_result blocks it received; here `fn(messages)` does the same,
    so aggregation and re-delegation genuinely depend on what came back through the hub.
    """
    fn: Callable[[list[dict]], Turn]


def _received_results(messages: list[dict]) -> list[dict]:
    """Parsed, successful tool_result contents in the coordinator's history, oldest first."""
    out = []
    for m in messages:
        if m["role"] != "user" or isinstance(m["content"], str):
            continue
        for b in m["content"]:
            if b.get("type") == "tool_result" and not b.get("is_error"):
                out.append(json.loads(b["content"]))
    return out


def hub_findings(messages: list[dict]) -> list[dict]:
    """Aggregate the search findings the coordinator RECEIVED (deduplicated, sources kept)."""
    seen, out = set(), []
    for res in _received_results(messages):
        for f in res.get("findings", []):
            key = (f.get("claim"), f.get("source_id"))
            if "source_id" in f and key not in seen:
                seen.add(key)
                out.append(f)
    return out


def last_synthesis_gaps(messages: list[dict]) -> list[str]:
    """Gaps reported by the most recent synthesis result (synthesis findings carry `source_ids`)."""
    synth = [r for r in _received_results(messages) if any("source_ids" in f for f in r.get("findings", []))]
    return synth[-1]["gaps"] if synth else []


# --- A standard research team (used by the examples) -----------------------------------------
TOPICS = ["crops", "livestock", "supply-chain", "farm-labour"]


def claims_for(topic: str) -> list[dict]:
    """The structured claims a search subagent returns for a topic (deterministic in mock mode)."""
    return [{"claim": f"{s['title']} reports AI adoption in {topic}.", "source_id": s["source_id"], "date": s["date"]}
            for s in search_corpus(topic)]


def research_team(failing: Optional[dict[str, str]] = None) -> dict[str, Subagent]:
    """One search subagent per subtopic (distinct scopes avoid duplicated work) + a synthesiser."""
    failing = failing or {}
    team = {
        f"search_{t.replace('-', '_')}": Subagent(
            name=f"search_{t.replace('-', '_')}",
            description=f"Find sources about AI in {t} ONLY. Returns claims with source_id and date.",
            system=f"You research AI in {t}. Report structured claims with sources.",
            tools=("search_corpus",), script_for=search_script(t), fail_with=failing.get(t))
        for t in TOPICS
    }
    team["synthesis"] = Subagent(
        name="synthesis", description="Combine findings supplied in the task into a report; report coverage gaps.",
        system="You synthesise ONLY the findings given in your task. Keep source ids. Report gaps.",
        tools=(), script_for=synthesis_script(TOPICS))
    return team
