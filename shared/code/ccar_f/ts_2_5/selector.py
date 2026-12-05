"""Which built-in tool for which job, and which tools a session has by default.

The selection rules are the guide's: content search -> Grep, path patterns -> Glob, a known file in full -> Read,
a targeted change to unique text -> Edit, a whole-file result or a fallback -> Write after a full Read. The
second half models the documented default tool set (discrepancy X-14), including the difference between `--tools` (exactly the tools listed) and `--allowedTools` (naming either Grep or Glob restores both); it is a model of the conditions, not Claude Code.
"""
from __future__ import annotations

# need -> (tool, reason). Keys are the questions to ask about the job.
RULES: dict[str, tuple[str, str]] = {
    "text-in-files": ("Grep", "the answer depends on what the files CONTAIN: names, error messages, imports"),
    "file-names": ("Glob", "the answer depends on what the files are CALLED: a naming pattern or an extension"),
    "one-known-file": ("Read", "you know the path and need its content in context"),
    "change-unique-text": ("Edit", "a small change at a place that can be pinned down by text that occurs once"),
    "change-repeated-text": ("Read + Write", "the anchor is not unique and cannot be made so cheaply: read the whole file, write it back whole"),
    "new-or-whole-file": ("Write", "creating a file, or replacing most of it"),
    "run-or-inspect-system": ("Bash", "run tests, git, builds and other commands; not a substitute for the file tools"),
}


def select_tool(need: str) -> dict:
    tool, why = RULES[need]
    return {"need": need, "tool": tool, "why": why}


def classify(goal: dict) -> str:
    """Turn a described job into one of the RULES keys.

    goal keys: asks_about ('contents' | 'names' | 'one-file' | 'change' | 'create' | 'command'),
               anchor_unique (bool, only for 'change').
    """
    kind = goal["asks_about"]
    if kind == "contents":
        return "text-in-files"
    if kind == "names":
        return "file-names"
    if kind == "one-file":
        return "one-known-file"
    if kind == "change":
        return "change-unique-text" if goal.get("anchor_unique", False) else "change-repeated-text"
    if kind == "create":
        return "new-or-whole-file"
    return "run-or-inspect-system"


def dedicated_search_tools(platform: str, tools_option: set[str] | None = None,
                           allowed_tools_option: set[str] | None = None, bash_removed: bool = False,
                           subagent_lists_without_bash: set[str] | None = None) -> set[str]:
    """Which of Grep and Glob are present as dedicated tools.

    macOS, Linux and WSL: absent by default. `--tools` gives exactly the tools listed, so listing one of them
    gives that one. Naming either Glob or Grep in `--allowedTools` restores both. Removing Bash restores both, and a
    subagent that lists them and omits Bash has them. A settings-file allow rule does not restore anything, so it is
    not a parameter. Windows: Glob is in the default set (the model says nothing about Grep there). Teaching
    simplification: `--tools` on Windows is not modelled.
    """
    present: set[str] = set()
    if platform == "windows":
        present.add("Glob")
    present |= {t for t in (tools_option or set()) if t in ("Grep", "Glob")}
    if allowed_tools_option and allowed_tools_option & {"Grep", "Glob"}:
        present |= {"Grep", "Glob"}
    if bash_removed:
        present |= {"Grep", "Glob"}
    present |= {t for t in (subagent_lists_without_bash or set()) if t in ("Grep", "Glob")}
    return present


def how_a_search_runs(platform: str, tool: str, **kw) -> str:
    """'dedicated tool' or 'Bash find/grep' for a content or path search, which decides what hooks and rules see."""
    return "dedicated tool" if tool in dedicated_search_tools(platform, **kw) else "Bash find/grep"
