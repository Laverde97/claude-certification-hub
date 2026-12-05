"""tool_choice semantics and a mock model that respects them (a teaching model, not Claude).

Request shapes (Messages API): {"type": "auto"}, {"type": "any"}, {"type": "tool", "name": "..."} and {"type": "none"}.
What each guarantees, as the guide teaches it:
  auto  - the model decides: it may call a tool or answer in text.
  any   - the model must call SOME tool; which one is its choice.
  tool  - the model must call THE named tool.
  none  - the model must not call tools.
Current documentation adds a restriction that the guide does not mention (see request_error and discrepancy X-08).
"""
from __future__ import annotations

# From the current documentation (consulted 2026-11-28): "any" and "tool" return HTTP 400 on these models.
RESTRICTED_MODELS = ("Claude Fable 5.2", "Claude Mythos 5.2", "Claude Opus 5.5", "Claude Sonnet 5.5",
                     "Claude Fable 5.1", "Claude Mythos 5.1")


def auto() -> dict: return {"type": "auto"}
def any_() -> dict: return {"type": "any"}
def tool(name: str) -> dict: return {"type": "tool", "name": name}
def none() -> dict: return {"type": "none"}


def request_error(model: str, tool_choice: dict, thinking: dict | None = None) -> str | None:
    """Reproduce, offline, the documented 400 for forced choices; None means the request is not rejected here."""
    if tool_choice["type"] not in ("any", "tool"):
        return None
    if thinking and thinking.get("type") == "enabled":
        return "400: 'any' and 'tool' are not supported with manual extended thinking"
    if model in RESTRICTED_MODELS:
        return f"400: 'any' and 'tool' are not supported on {model}"
    return None


def text(content: str) -> dict:
    return {"stop_reason": "end_turn", "content": [{"type": "text", "text": content}]}


def call(name: str, inp: dict | None = None) -> dict:
    return {"stop_reason": "tool_use", "content": [{"type": "tool_use", "name": name, "input": inp or {}}]}


def respond(intent: dict, tools: list[str], tool_choice: dict) -> dict:
    """What the mock model returns. `intent` is what it would do under auto:
    {"text": "..."} or {"tool": "name", "input": {...}}, plus an optional "any_pick" (the tool it would pick
    when it must call something). The scripted intent stands in for model behaviour; it is an assumption."""
    kind = tool_choice["type"]
    if kind == "none":
        return text(intent.get("text", "(answer without tools)"))
    if kind == "tool":
        return call(tool_choice["name"], intent.get("input") if intent.get("tool") == tool_choice["name"] else {})
    if intent.get("tool") in tools:
        return call(intent["tool"], intent.get("input"))
    if kind == "any":
        return call(intent.get("any_pick", tools[0]))
    return text(intent.get("text", "(conversational reply)"))


def validate_response(tool_choice: dict, tools: list[str], response: dict) -> list[str]:
    """Check a response against the request. Empty list = the response respects tool_choice."""
    issues: list[str] = []
    calls = [b for b in response["content"] if b["type"] == "tool_use"]
    kind = tool_choice["type"]
    if kind in ("any", "tool") and not calls:
        issues.append(f"tool_choice {kind!r} but the response has no tool call")
    if kind == "none" and calls:
        issues.append("tool_choice 'none' but the response calls a tool")
    if kind == "tool" and any(c["name"] != tool_choice["name"] for c in calls):
        issues.append(f"forced tool {tool_choice['name']!r} was not the one called")
    issues += [f"unknown tool {c['name']!r}" for c in calls if c["name"] not in tools]
    return issues
