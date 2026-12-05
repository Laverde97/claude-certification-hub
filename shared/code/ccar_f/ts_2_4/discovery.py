"""Tool discovery across the configured servers, naming, allow patterns and description-driven preference."""
from __future__ import annotations

import fnmatch
import re

from .fixtures import SERVER_TOOLS


def tool_name(server: str, tool: str) -> str:
    """MCP tools are named mcp__<server>__<tool> (documented, consulted 2026-11-28)."""
    return f"mcp__{server}__{tool}"


def discover(resolved: dict, deferred: bool = False) -> list[dict]:
    """Tools of EVERY configured server, listed together at connection time (the guide's statement).

    With deferred=True the entries carry only the name, as when current Claude Code defers tool definitions
    and loads them on demand (MCP tool search, on by default per the documentation). Either way every server's
    tools are available to the agent; only the moment their definitions load differs.
    """
    out = []
    for server in sorted(resolved["servers"]):
        for tool, description in SERVER_TOOLS.get(server, []):
            out.append({"name": tool_name(server, tool), "description": None if deferred else description})
    return out


def allowed(name: str, patterns: list[str]) -> bool:
    """allowed_tools-style pattern matching, e.g. 'mcp__issues__*' matches every tool of the issues server. Teaching model: in the SDK, allowed_tools pre-approves matches and does not restrict other tools."""
    return any(fnmatch.fnmatchcase(name, p) for p in patterns)


_STOP = {"the", "a", "an", "of", "in", "on", "for", "to", "and", "or", "by", "with", "not", "use", "is", "are", "find"}


def _words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z]+", text.lower()) if len(w) > 2 and w not in _STOP}


def prefer(task: str, candidates: dict[str, str]) -> str:
    """Pick the candidate whose description shares the most words with the task.

    ILLUSTRATIVE ASSUMPTION, not a model of Claude: a tie goes to the first candidate listed, which the
    examples make the built-in tool, to represent 'the familiar tool wins when nothing distinguishes the other'.
    """
    scores = {name: len(_words(task) & _words(desc)) for name, desc in candidates.items()}
    best = max(scores.values())
    return next(n for n in candidates if scores[n] == best)
