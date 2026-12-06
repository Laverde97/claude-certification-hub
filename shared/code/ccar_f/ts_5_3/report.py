"""What a subagent found, and the three forms in which it can cross to the coordinator."""
from __future__ import annotations

import json
from dataclasses import dataclass, field

from .world import Feed, FeedError

MAX_LOCAL_ATTEMPTS = 3   # a teaching choice; a team sets its own


@dataclass
class Report:
    source: str
    query: str
    outcome: str                      # ok | empty | partial | failed
    items: list = field(default_factory=list)
    failure_type: str | None = None   # timeout | denied | cutoff
    attempts: int = 1
    retryable: bool = False
    alternatives: list = field(default_factory=list)
    detail: str = ""
    total: int | None = None


def investigate(feed: Feed, q: str, local_recovery: bool = True) -> Report:
    """One subagent's work on one feed. Transient failures are retried here, up to a cap."""
    attempts = 0
    while True:
        attempts += 1
        try:
            items = feed.query(q)
            return Report(feed.name, q, "ok" if items else "empty", items, attempts=attempts)
        except FeedError as e:
            if e.kind == "timeout" and local_recovery and attempts < MAX_LOCAL_ATTEMPTS:
                continue
            alts = list(feed.alternatives)
            if e.kind == "cutoff":
                return Report(feed.name, q, "partial", list(e.partial), "cutoff", attempts, True, alts, e.detail, e.total)
            return Report(feed.name, q, "failed", [], e.kind, attempts, e.kind == "timeout", alts, e.detail)


def structured(r: Report) -> dict:
    """The message the unit recommends: the kind of failure, what was tried, what was found, what else to try."""
    if r.outcome in ("ok", "empty"):
        return {"status": "ok", "items": r.items, "attempts": r.attempts}
    msg = {"status": "partial" if r.outcome == "partial" else "error", "failure_type": r.failure_type,
           "attempted": r.query, "source": r.source, "attempts": r.attempts, "retryable": r.retryable,
           "partial_results": r.items, "alternatives": r.alternatives, "detail": r.detail}
    if r.total is not None:
        msg["total"] = r.total
    return msg


def generic(r: Report) -> dict:
    """Anti-pattern: every failure becomes the same status."""
    if r.outcome in ("ok", "empty"):
        return {"status": "ok", "items": r.items}
    return {"status": "error", "message": "lookup failed"}


def suppressed(r: Report) -> dict:
    """Anti-pattern: a failure is reported as a success, with whatever was collected."""
    return {"status": "ok", "items": r.items}


STYLES = {"structured": structured, "generic": generic, "suppressed": suppressed}


def final_message(r: Report) -> str:
    """Only a subagent's final message reaches the parent, so the structured report is written into it."""
    return json.dumps(structured(r), sort_keys=True)


def read_final_message(text: str) -> dict:
    return json.loads(text)


def tool_result_block(r: Report) -> dict:
    """The Messages API block for a failed client tool: is_error is a single boolean, so the kind travels in content."""
    return {"type": "tool_result", "is_error": r.outcome == "failed", "content": json.dumps(structured(r), sort_keys=True)}


# Anti-patterns that the unit describes, written as code so that their effect can be shown.
def repeat_refused(feed: Feed, q: str, times: int = 3) -> dict:
    """Anti-pattern: repeating a refusal. Returns what the repeats achieved."""
    answers = []
    for _ in range(times):
        try:
            feed.query(q)
            answers.append("answered")
        except FeedError as e:
            answers.append(e.kind)
    return {"calls": feed.calls, "failure_type": answers[-1], "answers": answers}


def retry_without_cap(feed: Feed, q: str, safety_stop: int = 50) -> dict:
    """Anti-pattern: retry until it works. The safety stop exists only so that this demonstration ends."""
    while feed.calls < safety_stop:
        try:
            return {"calls": feed.calls + 1, "result": feed.query(q), "stopped_by": "success"}
        except FeedError:
            continue
    return {"calls": feed.calls, "result": None, "stopped_by": "safety stop"}


def process_batch(records: list[dict], report_skips: bool) -> dict:
    """Process records; a failing record is either skipped silently (anti-pattern) or listed in the report."""
    done = [r["id"] for r in records if not r.get("bad")]
    skipped = [r["id"] for r in records if r.get("bad")]
    msg = {"status": "complete", "processed": len(done)}
    if report_skips:
        msg = {"status": "partial", "processed": len(done), "skipped": skipped, "total": len(records)}
    return msg
