"""Deterministic stand-in for `anthropic.Anthropic()` used by every TS 1.1 example.

Why a mock?
  * The examples must run offline, for free, and give identical output every time.
  * The mock returns objects with the same shape as the SDK's `Message` (`stop_reason`,
    `content` blocks with `type` / `id` / `name` / `input` / `text`, `usage`), so the loop
    code is the same code you would run against the real API. A test validates every
    scripted response against `anthropic.types.Message` (tests/unit/test_ts11_code.py).
  * It enforces the main *tool-use contract* rules the real API enforces: every `tool_use`
    needs exactly one matching `tool_result` (same id) in the next user turn, results come
    first in that turn, and results cannot answer ids that were never requested. A loop
    that breaks these rules fails here with the same kind of error the API returns
    (HTTP 400) instead of silently "working". It is a teaching subset of the API's
    validation, not a complete reimplementation.
  * Like the API, it merges consecutive turns of the same role before validating
    ("Consecutive user or assistant turns in your request will be combined into a single
    turn" — Messages API reference, https://platform.claude.com/docs/en/api/messages/create,
    consulted 2026-11-25).

The model's decisions are scripted (a mock cannot reason). The *loop* around it is real.
"""
from __future__ import annotations

import copy
from dataclasses import dataclass, field
from typing import Any, Callable, Optional, Union

MOCK_MODEL = "claude-opus-5-5"  # the id real requests would use; see the unit's references


# --- Response objects (same attribute names as the SDK types) ---------------------------
@dataclass
class TextBlock:
    text: str
    type: str = "text"

    def to_dict(self) -> dict:
        return {"type": self.type, "text": self.text}


@dataclass
class ToolUseBlock:
    id: str
    name: str
    input: dict
    type: str = "tool_use"

    def to_dict(self) -> dict:
        return {"type": self.type, "id": self.id, "name": self.name, "input": self.input}


@dataclass
class ThinkingBlock:
    """Current models may return thinking blocks; a loop must append them back unchanged."""
    thinking: str = ""
    signature: str = "mock-signature"
    type: str = "thinking"

    def to_dict(self) -> dict:
        return {"type": self.type, "thinking": self.thinking, "signature": self.signature}


Block = Union[TextBlock, ToolUseBlock, ThinkingBlock]


@dataclass
class Usage:
    input_tokens: int
    output_tokens: int

    def to_dict(self) -> dict:
        return {"input_tokens": self.input_tokens, "output_tokens": self.output_tokens}


@dataclass
class Message:
    id: str
    content: list[Block]
    stop_reason: str
    usage: Usage
    model: str = MOCK_MODEL
    role: str = "assistant"
    type: str = "message"
    stop_sequence: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "id": self.id, "type": self.type, "role": self.role, "model": self.model,
            "content": [b.to_dict() for b in self.content], "stop_reason": self.stop_reason,
            "stop_sequence": self.stop_sequence, "usage": self.usage.to_dict(),
        }


# --- Script --------------------------------------------------------------------------
@dataclass
class Turn:
    """One scripted model response.

    `needs_max_tokens`: if the request's max_tokens is lower, the mock returns a truncated
    response (stop_reason="max_tokens") and does NOT advance the script: an incomplete
    tool_use block if the turn calls a tool, or a cut-off text otherwise.
    `expect_tool_results`: optional check of the tool_result contents the model receives.
    """
    content: list[Block]
    stop_reason: str
    output_tokens: int = 40
    needs_max_tokens: int = 0
    expect: Optional[Callable[[list[dict]], None]] = None


class MockAPIError(Exception):
    """Mirrors an HTTP 400 invalid_request_error from the real API."""

    def __init__(self, message: str):
        super().__init__(f"400 invalid_request_error: {message}")


def _get(obj: Any, key: str, default: Any = None) -> Any:
    return obj.get(key, default) if isinstance(obj, dict) else getattr(obj, key, default)


def _blocks(content: Any) -> list[Any]:
    return [{"type": "text", "text": content}] if isinstance(content, str) else list(content)


def merge_consecutive_turns(messages: list[dict]) -> list[dict]:
    """Combine consecutive same-role turns into one, as the API does."""
    merged: list[dict] = []
    for msg in messages:
        blocks = _blocks(msg["content"])
        if merged and merged[-1]["role"] == msg["role"]:
            merged[-1]["content"].extend(blocks)
        else:
            merged.append({"role": msg["role"], "content": list(blocks)})
    return merged


def validate_conversation(messages: list[dict]) -> None:
    """The subset of API validation that matters for agentic loops."""
    if not messages or messages[0]["role"] != "user":
        raise MockAPIError("messages must start with a user turn")
    for i, msg in enumerate(messages):
        if msg["role"] not in ("user", "assistant"):
            raise MockAPIError(f"messages[{i}]: unknown role {msg['role']!r}")
        blocks = _blocks(msg["content"])
        if not blocks or all(_get(b, "type") == "text" and not _get(b, "text") for b in blocks):
            raise MockAPIError(f"messages[{i}]: content must not be empty")
    turns = merge_consecutive_turns(messages)
    for i, turn in enumerate(turns):
        if turn["role"] != "user":
            continue
        results = [_get(b, "tool_use_id") for b in turn["content"] if _get(b, "type") == "tool_result"]
        prev_ids = []
        if i > 0:
            prev_ids = [_get(b, "id") for b in turns[i - 1]["content"] if _get(b, "type") == "tool_use"]
        if results and not prev_ids:
            raise MockAPIError(f"turn {i}: tool_result blocks without tool_use blocks in the previous assistant turn")
        if len(results) != len(set(results)):
            raise MockAPIError(f"turn {i}: duplicate tool_result for the same tool_use_id")
        if prev_ids:
            kinds = [_get(b, "type") for b in turn["content"]]
            n = kinds.count("tool_result")
            if kinds[:n] != ["tool_result"] * n:
                raise MockAPIError(f"turn {i}: tool_result blocks must come first in the content array")
            missing = sorted(set(prev_ids) - set(results))
            unknown = sorted(set(results) - set(prev_ids))
            if missing:
                raise MockAPIError(f"tool_use ids without a tool_result in the next turn: {missing}")
            if unknown:
                raise MockAPIError(f"tool_result for unknown tool_use ids: {unknown}")
    last = turns[-1]
    if last["role"] == "assistant" and any(_get(b, "type") == "tool_use" for b in last["content"]):
        raise MockAPIError("conversation ends with unanswered tool_use blocks")


class _Messages:
    def __init__(self, owner: "MockAnthropic"):
        self._owner = owner

    def create(self, *, model: str, max_tokens: int, messages: list[dict], **kwargs: Any) -> Message:
        o = self._owner
        validate_conversation(messages)
        o.requests.append({"model": model, "max_tokens": max_tokens, "messages": copy.deepcopy(_plain(messages)), **{k: v for k, v in kwargs.items() if k != "tools"}, "tool_names": [t["name"] for t in kwargs.get("tools", [])]})
        if o._cursor >= len(o.script):
            raise RuntimeError("mock script exhausted: the loop asked for more turns than the scenario defines")
        turn = o.script[o._cursor]
        in_tokens = 120 + 60 * len(messages)
        if turn.needs_max_tokens and max_tokens < turn.needs_max_tokens:
            # Simulate a response cut off by max_tokens: a tool call loses (part of) its input,
            # a text answer is cut mid-sentence. The script does not advance.
            o._serial += 1
            return Message(id=f"msg_mock_{o._serial:03d}", content=_truncate(turn.content),
                           stop_reason="max_tokens", usage=Usage(in_tokens, max_tokens), model=model)
        if turn.expect:
            turn.expect(_last_tool_results(messages))
        o._cursor += 1
        o._serial += 1
        return Message(id=f"msg_mock_{o._serial:03d}", content=copy.deepcopy(turn.content),
                       stop_reason=turn.stop_reason, usage=Usage(in_tokens, turn.output_tokens), model=model)


def _truncate(content: list[Block]) -> list[Block]:
    out: list[Block] = []
    for block in content:
        if isinstance(block, ToolUseBlock):
            out.append(ToolUseBlock(block.id, block.name, {}))  # input incomplete: never execute it
            return out
        if isinstance(block, TextBlock):
            out.append(TextBlock(block.text[: max(1, len(block.text) // 3)]))
            return out
        out.append(copy.deepcopy(block))
    return out


def _plain(messages: list[dict]) -> list[dict]:
    out = []
    for m in messages:
        blocks = _blocks(m["content"])
        out.append({"role": m["role"], "content": [b.to_dict() if hasattr(b, "to_dict") else b for b in blocks]})
    return out


def _last_tool_results(messages: list[dict]) -> list[dict]:
    last = messages[-1]
    return [b for b in _blocks(last["content"]) if _get(b, "type") == "tool_result"]


@dataclass
class MockAnthropic:
    """Drop-in for `anthropic.Anthropic()` exposing `.messages.create(...)`."""
    script: list[Turn]
    requests: list[dict] = field(default_factory=list)
    _cursor: int = 0
    _serial: int = 0

    def __post_init__(self) -> None:
        self.messages = _Messages(self)

    @property
    def turns_used(self) -> int:
        return self._cursor


def make_client(script: list[Turn], live: bool = False) -> Any:
    """Mock client by default. `live=True` returns the real SDK client.

    Live mode makes **billed** API calls. It is never used by this project's tests or
    build; run it yourself only with your own key in a local, git-ignored `.env`.
    """
    if not live:
        return MockAnthropic(script)
    import anthropic  # imported lazily: the mock path needs only the standard library

    return anthropic.Anthropic()  # reads ANTHROPIC_API_KEY (or other configured credentials)
