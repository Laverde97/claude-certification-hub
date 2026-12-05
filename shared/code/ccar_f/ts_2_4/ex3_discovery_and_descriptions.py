"""Example 3 — discovery across servers, allow patterns, deferred definitions and description-driven preference.

Run: python3 -m ccar_f.ts_2_4.ex3_discovery_and_descriptions
"""
from __future__ import annotations

import sys

from . import config, discovery
from .fixtures import FAKE_ENV, PROJECT_MCP_JSON, USER_CONFIG

MINIMAL = "Search issues"
DETAILED = ("Search the team's issue tracker by text, label or status. Returns issue id, title, status and a "
            "short summary. Use it for questions about tickets, bugs and tasks, not for searching source code.")
GREP = "Search file contents in the repository with a regular expression"
TASK = "find open bug tickets about checkout in the tracker"


def main(argv: list[str]) -> None:
    resolved = config.resolve(PROJECT_MCP_JSON, USER_CONFIG, {**FAKE_ENV, "DOCS_API_KEY": "test-key-not-real"})
    print("== every configured server's tools, together")
    for t in discovery.discover(resolved):
        print(f"  {t['name']:36} {t['description']}")
    print("== the same list with deferred definitions (names only)")
    print(f"  {[t['name'] for t in discovery.discover(resolved, deferred=True)][:3]} ... descriptions={discovery.discover(resolved, deferred=True)[0]['description']}")
    print("== allow patterns")
    names = [t["name"] for t in discovery.discover(resolved)]
    for patterns in (["mcp__issues__*"], ["mcp__issues__get_issue", "mcp__docs__*"], []):
        print(f"  {patterns} -> {[n for n in names if discovery.allowed(n, patterns)]}")
    print("== which tool is preferred for the task (illustrative scoring, tie goes to the built-in)")
    for label, description in (("minimal description", MINIMAL), ("detailed description", DETAILED)):
        pick = discovery.prefer(TASK, {"Grep": GREP, "mcp__issues__search_issues": description})
        print(f"  {label:21} -> {pick}")
    code_task = "search source code for a regular expression"
    pick = discovery.prefer(code_task, {"Grep": GREP, "mcp__issues__search_issues": DETAILED})
    print(f"  detailed, code task   -> {pick}   ({code_task!r})")


if __name__ == "__main__":
    main(sys.argv[1:])
