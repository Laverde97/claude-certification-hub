"""Decide, per custom_id, what to do with a result, and build the follow-up batch."""
from __future__ import annotations

from .model import INPUT_LIMIT, input_tokens, make_request

MAX_ROUNDS = 3  # teaching choice: submissions per document before a person looks


def action(result: dict) -> str:
    kind = result["type"]
    if kind == "succeeded":
        stop = result["message"]["stop_reason"]
        if stop == "end_turn":
            return "keep"
        return "raise max_tokens" if stop == "max_tokens" else "inspect"
    if kind == "expired":
        return "send unchanged"
    if kind == "canceled":
        return "ask why it was canceled"
    error = result["error"]["error"]
    if error["type"] != "invalid_request_error":
        return "send unchanged"
    return "split document" if "too long" in error["message"] else "fix the request"


def split(custom_id: str, tokens: int, limit: int = INPUT_LIMIT, margin: float = 0.8) -> list[tuple[str, int]]:
    """Cut one document into parts that stay under a margin of the limit."""
    room = int(limit * margin)
    count = -(-tokens // room)
    ids = [f"{custom_id}_part{i + 1}" for i in range(count)]
    if len(ids[-1]) > 64:
        raise ValueError(f"{custom_id}: too long to derive part identifiers; map it to a shorter one")
    return [(part, tokens // count + (1 if i < tokens % count else 0)) for i, part in enumerate(ids)]


def follow_up(requests: list[dict], results: list[dict],
              round_number: int = 1) -> tuple[list[dict], dict[str, str]]:
    """Build requests only for the results that need another attempt, matched by custom_id."""
    sent = {r["custom_id"]: r for r in requests}
    again, plan = [], {}
    for item in results:
        cid, todo = item["custom_id"], action(item["result"])
        plan[cid] = todo
        original = sent[cid]
        if todo != "keep" and round_number >= MAX_ROUNDS:
            plan[cid] = "route to a person"
            continue
        if todo == "send unchanged":
            again.append(original)
        elif todo == "raise max_tokens":
            again.append(make_request(cid, input_tokens(original), max_tokens=4096))
        elif todo == "split document":
            again += [make_request(part, size) for part, size in split(cid, input_tokens(original))]
    return sorted(again, key=lambda r: r["custom_id"]), plan
