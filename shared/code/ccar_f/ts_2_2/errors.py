"""Error responses shaped like an MCP CallToolResult: a teaching model of the response DESIGN.

What is standard and what is convention:

  * STANDARD (MCP specification, version 2026-07-28): a tool call that reached the tool and failed
    during execution is reported in the normal result with `isError: true`; protocol-level
    problems (an unknown tool, a malformed request) are JSON-RPC errors instead. The Messages API
    has the matching flag `is_error` on a `tool_result` block.
  * CONVENTION (taught by the exam guide, NOT part of the MCP specification): the fields
    `errorCategory`, `isRetryable`, a human-readable description and a customer-friendly message.
    The specification does not define them. This module carries them as JSON text inside the
    result's `content`, which is one possible place; a server may choose another.

The four categories and their default retry flag are teaching choices that follow the guide:
only a transient error is worth repeating unchanged.
"""
from __future__ import annotations

import json
import re

CATEGORIES = {"transient": True, "validation": False, "business": False, "permission": False}
INTERNALS = re.compile(r"traceback|select |insert |\.internal|\bstack\b|0x[0-9a-f]+|\d+\.\d+\.\d+\.\d+|password|token", re.I)


def text_result(text: str, is_error: bool = False) -> dict:
    """A CallToolResult-shaped dict: content blocks plus the isError flag."""
    return {"isError": is_error, "content": [{"type": "text", "text": text}]}


def success(data: dict) -> dict:
    return text_result(json.dumps(data, sort_keys=True))


def generic_error() -> dict:
    """The anti-pattern: a failure that says nothing about its kind."""
    return text_result("Operation failed", is_error=True)


def error_result(category: str, description: str, *, customer_message: str | None = None,
                 retry_after: int | None = None, hint: str | None = None) -> dict:
    payload = {"errorCategory": category, "isRetryable": CATEGORIES[category], "description": description}
    if customer_message is not None:
        payload["customerMessage"] = customer_message
    if retry_after is not None:
        payload["retryAfterSeconds"] = retry_after
    if hint is not None:
        payload["hint"] = hint
    return text_result(json.dumps(payload, sort_keys=True), is_error=True)


def parse(result: dict) -> tuple[bool, dict | None]:
    """Return (isError, structured payload or None). Plain text such as 'Operation failed' gives None."""
    text = result["content"][0]["text"]
    try:
        data = json.loads(text)
    except ValueError:
        return result["isError"], None
    return result["isError"], data if isinstance(data, dict) else None


def lint_error_payload(payload: dict) -> list[str]:
    """Problems that make an error payload misleading to an agent (empty list = consistent)."""
    problems = []
    cat = payload.get("errorCategory")
    if cat not in CATEGORIES:
        problems.append(f"unknown errorCategory {cat!r}")
    elif payload.get("isRetryable") is not CATEGORIES[cat]:
        problems.append(f"isRetryable={payload.get('isRetryable')!r} contradicts category {cat!r}")
    if not isinstance(payload.get("description"), str) or not payload["description"].strip():
        problems.append("missing human-readable description")
    if cat == "business" and not payload.get("customerMessage"):
        problems.append("business error without a customerMessage")
    leaked = INTERNALS.search(payload.get("customerMessage", "") or "")
    if leaked:
        problems.append(f"customerMessage exposes internals ({leaked.group(0).strip()!r})")
    return problems
