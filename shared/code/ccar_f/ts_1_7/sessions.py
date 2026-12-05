"""Session resumption and staleness: a teaching model (NOT Claude Code or the Agent SDK).

  * `NamedSessionStore` extends the TS 1.3 SessionStore with names, so a session can be
    resumed by name across work sessions (`claude --resume <name>` in the CLI), continued as
    is, or forked into an independent branch (`fork_session`, taught in TS 1.3).
  * Every file read is recorded in the history WITH a content hash. That is what makes
    staleness detectable: when the repository changes between work sessions, the tool
    results in the history still describe the old files.
  * Three ways to continue the next day:
      - resume as is            — fast, but stale tool results are treated as current;
      - resume and inform       — tell the agent exactly which files changed, so it re-reads
                                  only those (targeted re-analysis);
      - start fresh + summary   — when most results are stale, a new session seeded with a
                                  structured summary carries the conclusions, not the stale
                                  tool results.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path

from ..ts_1_3.subagents import SessionStore

WORKSPACES = json.loads((Path(__file__).parent / "data" / "workspace.json").read_text(encoding="utf-8"))
STALE_THRESHOLD = 0.5   # teaching assumption: above half stale, a fresh start is cheaper and safer


def digest(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:10]


@dataclass
class NamedSessionStore(SessionStore):
    names: dict[str, str] = field(default_factory=dict)

    def create_named(self, name: str, first_message: str) -> str:
        if name in self.names:
            raise ValueError(f"a session named {name!r} already exists")
        sid = self.create(first_message)
        self.names[name] = sid
        return sid

    def resume_named(self, name: str, fork_session: bool = False) -> str:
        if name not in self.names:
            raise KeyError(f"no session named {name!r}; known: {sorted(self.names)}")
        return self.resume(self.names[name], fork_session=fork_session)

    def read_file(self, sid: str, workspace: dict, path: str) -> str:
        """Record a file read as a tool result that carries the content hash."""
        text = workspace[path]
        self.append(sid, "tool_result", json.dumps({"read": path, "sha": digest(text), "content": text}))
        return text

    def note(self, sid: str, finding: str) -> None:
        self.append(sid, "assistant", finding)

    def reads(self, sid: str) -> dict[str, str]:
        """path -> hash of the LAST read of that path in the session history."""
        out: dict[str, str] = {}
        for m in self.sessions[sid]:
            if m["role"] == "tool_result":
                r = json.loads(m["content"])
                out[r["read"]] = r["sha"]
        return out

    def findings(self, sid: str) -> list[str]:
        return [m["content"] for m in self.sessions[sid] if m["role"] == "assistant"]


def stale_files(store: NamedSessionStore, sid: str, workspace: dict) -> dict[str, str]:
    """Files read in the session whose current content differs: 'changed' or 'deleted'."""
    out = {}
    for path, sha in store.reads(sid).items():
        if path not in workspace:
            out[path] = "deleted"
        elif digest(workspace[path]) != sha:
            out[path] = "changed"
    return out


def change_notice(stale: dict[str, str], unread_changed: list[str]) -> str:
    """The message that tells a resumed session exactly which files changed (targeted re-analysis).

    It NAMES the files (a raw diff may be attached separately) and never paraphrases the change.
    """
    lines = ["Since your last analysis these files changed; re-read only these before answering:"]
    lines += [f"- {p} ({state})" for p, state in sorted(stale.items())]
    lines.append("Do not rely on your earlier results for those files.")
    if unread_changed:
        lines.append("Changed files you have not read: " + ", ".join(sorted(unread_changed)))
    return "\n".join(lines)


def structured_summary(store: NamedSessionStore, sid: str, stale: dict[str, str]) -> str:
    """A fresh session's first message: conclusions and open questions, not raw tool results."""
    return json.dumps({
        "goal": store.sessions[sid][0]["content"],
        "findings_from_previous_session": [f"Hypothesis: {f}" for f in store.findings(sid)],
        "files_changed_since": sorted(stale),
        "instruction": "Treat earlier findings as hypotheses; verify them against the current code.",
    }, ensure_ascii=False)


def choose_strategy(stale: dict[str, str], files_read: int, prior_context_relevant: bool = True) -> str:
    if not prior_context_relevant:
        return "start fresh"
    if not stale:
        return "resume as is"
    fraction = len(stale) / max(1, files_read)
    return "start fresh with a structured summary" if fraction > STALE_THRESHOLD else "resume and inform about changed files"
