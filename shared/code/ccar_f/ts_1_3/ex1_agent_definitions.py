"""Example 1 — configuring subagents: the spawning tool and AgentDefinition.

Run: python3 -m ccar_f.ts_1_3.ex1_agent_definitions

What to observe:
  * under the exam guide's model, a coordinator whose allowlist lacks the spawning tool
    ("Task" in the guide, "Agent" today; X-01, X-11) cannot invoke any subagent;
  * each AgentDefinition states a routable description, its own prompt, a restricted tool
    list and a model; omitting `tools` silently grants every tool;
  * the lint flags the vague, over-privileged definition before it reaches production.
"""
from __future__ import annotations

import sys

from .subagents import AgentDefinition, CoordinatorOptions, effective_tools, lint_agent

AVAILABLE = ["Read", "Grep", "Glob", "WebSearch", "WebFetch", "Write", "Edit", "Bash", "Agent"]

GOOD = {
    "web-researcher": AgentDefinition(
        description="Searches the web for sources on an assigned subtopic and returns claims with URL and date.",
        prompt="You research ONE assigned subtopic. Return JSON findings with claim, url, date. Report gaps.",
        tools=["WebSearch", "WebFetch"], model="haiku"),
    "doc-analyst": AgentDefinition(
        description="Reads the local documents named in the task and extracts claims with document name and page.",
        prompt="Extract claims only from the documents named in your task. Keep doc_id and page for each claim.",
        tools=["Read", "Grep", "Glob"], model="sonnet"),
    "synthesiser": AgentDefinition(
        description="Combines findings supplied in the task into a cited report and lists remaining coverage gaps.",
        prompt="Use ONLY the findings in your task. Cite doc_id or url for every claim. List gaps explicitly.",
        tools=[], model="opus"),
}
BAD = {"helper": AgentDefinition(description="Helps with research.", prompt="Be helpful.")}  # tools omitted


def main(argv: list[str]) -> None:
    for allowed in (["Read", "WebSearch"], ["Read", "WebSearch", "Agent"]):
        print(f"[spawn] allowed_tools={allowed} -> can_spawn={CoordinatorOptions(allowed, GOOD).can_spawn()}")
    for name, d in {**GOOD, **BAD}.items():
        print(f"[agent] {name:<14} model={d.model or 'default'} tools={effective_tools(d, AVAILABLE)}")
    for name, d in {**GOOD, **BAD}.items():
        for issue in lint_agent(name, d, AVAILABLE):
            print(f"[lint]  {issue}")


if __name__ == "__main__":
    main(sys.argv[1:])
