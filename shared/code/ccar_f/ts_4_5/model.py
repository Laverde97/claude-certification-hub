"""A mock batch service. Nothing is sent anywhere.

It mirrors only the shape that the documentation describes for requests (custom_id, params)
and results (custom_id, result.type). Which request fails, and how, is planted here.
"""
from __future__ import annotations

import re

ID_PATTERN = re.compile(r"^[a-zA-Z0-9_-]{1,64}$")
INPUT_LIMIT = 100_000  # teaching limit in tokens, not the context window of any model

# contract id -> (input tokens, planted behaviour on the first submission)
CONTRACTS = {
    "lease-001": (20_000, "ok"),
    "lease-002": (240_000, "ok"),        # larger than the teaching limit
    "lease-003": (31_000, "short"),      # needs more than the first max_tokens
    "lease-004": (18_000, "server"),     # one-off service error
    "lease-005": (27_000, "expired"),    # not reached before the deadline of the batch
    "lease-006": (22_000, "ok"),
}


def make_request(custom_id: str, tokens: int, max_tokens: int = 1024) -> dict:
    return {"custom_id": custom_id,
            "params": {"model": "MODEL_ID", "max_tokens": max_tokens,
                       "messages": [{"role": "user", "content": f"<document tokens={tokens}>"}]}}


def input_tokens(request: dict) -> int:
    return int(re.search(r"tokens=(\d+)", request["params"]["messages"][0]["content"]).group(1))


def check_requests(requests: list[dict]) -> list[str]:
    """Checks worth running before submission."""
    problems, seen = [], set()
    for r in requests:
        cid = r["custom_id"]
        if not ID_PATTERN.match(cid):
            problems.append(f"{cid!r}: not 1-64 letters, digits, hyphens or underscores")
        if cid in seen:
            problems.append(f"{cid!r}: used twice")
        seen.add(cid)
    return problems


def _error(kind: str, message: str) -> dict:
    return {"type": "errored", "error": {"type": "error", "error": {"type": kind, "message": message}}}


def process(requests: list[dict], faults: dict[str, str]) -> list[dict]:
    """Return one result per request, deliberately NOT in submission order."""
    problems = check_requests(requests)
    if problems:
        raise ValueError("; ".join(problems))
    results = []
    for r in requests:
        cid, fault = r["custom_id"], faults.get(r["custom_id"], "ok")
        if input_tokens(r) > INPUT_LIMIT:
            result = _error("invalid_request_error", "prompt is too long")
        elif fault == "server":
            result = _error("api_error", "planted service error")
        elif fault == "expired":
            result = {"type": "expired"}
        else:
            stop = "max_tokens" if fault == "short" and r["params"]["max_tokens"] < 4096 else "end_turn"
            result = {"type": "succeeded", "message": {"stop_reason": stop, "text": f"terms of {cid}"}}
        results.append({"custom_id": cid, "result": result})
    return results[1::2][::-1] + results[0::2]
