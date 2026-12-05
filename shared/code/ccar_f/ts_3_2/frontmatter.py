"""A frontmatter parser and validator, `$ARGUMENTS` substitution, and the two readings of `allowed-tools`.

TEACHING MODEL. Documented facts it follows (Claude Code skills documentation, re-verified 2026-11-29; discrepancies
X-02 and X-17; the `allowed-tools` semantics were confirmed verbatim, other frontmatter details come from a summary of the page):

* a skill is a SKILL.md file with frontmatter; a file in `.claude/commands/` is the older format and still works, with the
  same frontmatter except `name` and `paths`;
* recognised fields: description, argument-hint, arguments, disable-model-invocation, user-invocable, allowed-tools,
  disallowed-tools, context, agent, background, model, paths (and `name` for skills);
* `allowed-tools` PRE-APPROVES the listed tools for the invoking turn and does not restrict the others;
  `disallowed-tools` (tools removed from the pool while the skill is active; it clears at the next message) and permission rules
  restrict;
* `context: fork` runs the skill as the prompt of a new subagent; `agent` picks the type;
* `argument-hint` is an autocomplete hint; `$ARGUMENTS` is the whole input and `$0`, `$1`... are 0-based positional arguments;
  when no placeholder receives the input, Claude Code appends `ARGUMENTS: <value>`, so typed input is never dropped.

TEACHING CHOICES (not statements about the product): the parser reads only scalars and flat lists, which is not YAML (tool lists are
split on commas and on whitespace outside parentheses, so `Bash(git add *) Bash(git commit *)` is two entries); words are split on
whitespace; the lint rules; refusing to run a skill whose required argument is missing (the guide says the hint
"prompts" the developer; the documentation describes an autocomplete hint); and the guide's reading of `allowed-tools`, which is
included so both readings can be compared.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

FIELDS = {"name", "description", "argument-hint", "arguments", "disable-model-invocation", "user-invocable", "allowed-tools",
          "disallowed-tools", "context", "agent", "background", "model", "paths"}
COMMAND_UNSUPPORTED = {"name", "paths"}
LIST_FIELDS = {"allowed-tools", "disallowed-tools"}
PLACEHOLDER = re.compile(r"\$ARGUMENTS|\$\d+")
CONVERSATION_CUES = ("we discussed", "earlier in this conversation", "above", "so far", "the last answer", "you just")


@dataclass
class Issue:
    level: str       # "error" | "warning" | "info"
    field: str
    message: str


def split_tools(raw: str) -> list[str]:
    """Split a tool list on commas and on whitespace that is outside parentheses."""
    items, current, depth = [], "", 0
    for ch in raw:
        depth += (ch == "(") - (ch == ")")
        if depth <= 0 and (ch == "," or ch.isspace()):
            if current:
                items.append(current)
            current = ""
        else:
            current += ch
    return items + ([current] if current else [])


def split_frontmatter(text: str) -> tuple[dict, str, list[Issue]]:
    """Return (fields, body, problems). A file with no leading `---` block has no frontmatter."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text, []
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        return {}, text, [Issue("error", "(frontmatter)", "opening --- without a closing ---")]
    fields: dict = {}
    problems: list[Issue] = []
    for raw in lines[1:end]:
        if not raw.strip():
            continue
        key, sep, value = raw.partition(":")
        if not sep:
            problems.append(Issue("error", raw.strip(), "line is not `key: value`"))
            continue
        key, value = key.strip(), value.strip()
        if key in LIST_FIELDS:
            value = split_tools(value.strip("[]"))
        fields[key] = value
    return fields, "\n".join(lines[end + 1:]) + "\n", problems


def uses_arguments(body: str) -> bool:
    return bool(PLACEHOLDER.search(body))


def validate(fields: dict, body: str, kind: str = "skill") -> list[Issue]:
    """Lint one file. `kind` is "skill" or "command"."""
    out: list[Issue] = []
    for key in fields:
        if key not in FIELDS:
            out.append(Issue("error", key, "not a recognised field (check the spelling: the field is `allowed-tools`, with a hyphen)"
                             if key.replace("_", "-") in FIELDS else "not a recognised field"))
        elif kind == "command" and key in COMMAND_UNSUPPORTED:
            out.append(Issue("warning", key, "a command file has the same frontmatter except `name` and `paths`; its name is the file name"))
    if "description" not in fields:
        out.append(Issue("warning", "description", "missing: the description is what stays in context so that the skill can be found"))
    if fields.get("context", "fork") != "fork":
        out.append(Issue("error", "context", f"unknown value {fields['context']!r}; `fork` is the documented value"))
    if "agent" in fields and fields.get("context") != "fork":
        out.append(Issue("warning", "agent", "picks the subagent type, which only matters with `context: fork`"))
    if "argument-hint" in fields and not uses_arguments(body):
        out.append(Issue("warning", "argument-hint", "the hint promises an argument but the body has no $ARGUMENTS or $0 placeholder, so the input is appended at the end instead of placed where it belongs"))
    if uses_arguments(body) and "argument-hint" not in fields:
        out.append(Issue("warning", "argument-hint", "the body uses arguments but nothing tells the developer what to type"))
    if fields.get("context") == "fork" and any(cue in body.lower() for cue in CONVERSATION_CUES):
        out.append(Issue("warning", "context", "the body refers to the conversation, which a forked subagent does not receive"))
    if "allowed-tools" in fields:
        out.append(Issue("info", "allowed-tools", "pre-approves these tools for the invoking turn; it does not block the others (X-17). "
                         "To restrict, use `disallowed-tools` (turn-scoped) or permission rules"))
    return out


def substitute(body: str, arguments: str) -> tuple[str, list[str]]:
    """Replace `$ARGUMENTS` with the whole argument string and `$0`, `$1`... with the words (0-based). Return (text, missing placeholders).

    If the body has no placeholder at all, the input is appended as `ARGUMENTS: <value>` (documented), so it is never dropped."""
    words = arguments.split()
    if arguments.strip() and not PLACEHOLDER.search(body):
        return body.rstrip("\n") + f"\nARGUMENTS: {arguments.strip()}\n", []
    missing: list[str] = []

    def one(match: re.Match) -> str:
        token = match.group(0)
        if token == "$ARGUMENTS":
            if arguments.strip():
                return arguments.strip()
        elif int(token[1:]) < len(words):
            return words[int(token[1:])]
        missing.append(token)
        return token

    return PLACEHOLDER.sub(one, body), missing


def tool_decision(fields: dict, tool: str, reading: str = "docs", deny_rules: frozenset = frozenset(), default: str = "ask") -> str:
    """What happens when the skill's turn wants `tool`.

    reading="docs": `allowed-tools` pre-approves, `disallowed-tools` and permission rules restrict, anything else falls back to `default`.
    reading="guide": `allowed-tools` is a restriction. Taught for the exam, labelled as the guide's wording (X-17).
    """
    allowed, disallowed = fields.get("allowed-tools", []), fields.get("disallowed-tools", [])
    if reading == "guide":
        if tool in deny_rules:
            return "denied"
        return "allowed" if tool in allowed else ("blocked" if allowed else default)
    if tool in disallowed or tool in deny_rules:
        return "denied"
    if tool in allowed:
        return "allowed without a prompt"
    return f"{default} (the permission settings decide)"
