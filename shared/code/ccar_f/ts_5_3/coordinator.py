"""A coordinator that decides what to do with each message and builds a briefing with coverage notes."""
from __future__ import annotations

from dataclasses import dataclass

from .report import STYLES, Report, investigate
from .world import Feed

MAX_COORDINATOR_RETRIES = 1


@dataclass
class Action:
    kind: str     # use | record_none | use_partial | retry_later | alternative | gap | blind
    why: str
    alternative: str | None = None


def decide(msg: dict) -> Action:
    """Choose a recovery from the message alone. A message that hides the kind of failure allows only a guess."""
    if msg["status"] == "ok":
        return Action("use" if msg["items"] else "record_none", "the query worked" if msg["items"] else "the query worked and matched nothing")
    if "failure_type" not in msg:
        return Action("blind", "failed, kind unknown: cannot tell a retryable failure from a permanent one")
    kind = msg["failure_type"]
    if kind == "cutoff":
        return Action("use_partial", f"{len(msg['partial_results'])} of {msg.get('total', '?')} records arrived; keep them and mark the rest")
    if kind == "timeout":
        return Action("retry_later", f"transient, {msg['attempts']} attempt(s) already made")
    if msg["alternatives"]:
        return Action("alternative", "refused here; another source is listed", msg["alternatives"][0])
    return Action("gap", "refused and nothing else listed")


def _line(topic: str, status: str, text: str, note: str = "") -> dict:
    return {"topic": topic, "status": status, "text": text, "note": note}


def handle(topic: str, feeds: dict[str, Feed], source: str, q: str, style: str, local_recovery: bool = True) -> tuple[dict, Action]:
    report = investigate(feeds[source], q, local_recovery)
    msg = STYLES[style](report)
    action = decide(msg)
    if action.kind == "use":
        note = f"recovered locally in {msg['attempts']} attempts" if msg.get("attempts", 1) > 1 else ""
        return _line(topic, "supported", "; ".join(msg["items"]), note), action
    if action.kind == "record_none":
        return _line(topic, "none_found", "none found", "the query succeeded and matched nothing"), action
    if action.kind == "use_partial":
        return _line(topic, "partial", "; ".join(msg["partial_results"]), msg['detail']), action
    if action.kind == "retry_later":
        for _ in range(MAX_COORDINATOR_RETRIES):
            again = investigate(feeds[source], q, local_recovery=False)
            if again.outcome == "ok":
                return _line(topic, "supported", "; ".join(again.items), "recovered by the coordinator's retry"), action
            if again.outcome == "empty":
                return _line(topic, "none_found", "none found", "the coordinator's retry succeeded and matched nothing"), action
        return _line(topic, "gap", "", f"{source} timed out after {msg['attempts']} attempts and a retry"), action
    if action.kind == "alternative":
        alt = investigate(feeds[action.alternative], q, local_recovery)
        if alt.outcome == "ok":
            return _line(topic, "alternative", "; ".join(alt.items), f"{source} refused ({msg['detail']}); used {action.alternative}"), action
        return _line(topic, "gap", "", f"{source} refused and {action.alternative} failed too"), action
    if action.kind == "blind":
        again = investigate(feeds[source], q, local_recovery)       # a guess: maybe it was transient
        if again.outcome == "ok":
            return _line(topic, "supported", "; ".join(again.items), "a blind retry worked"), action
        if again.outcome == "empty":
            return _line(topic, "none_found", "none found", "a blind retry succeeded and matched nothing"), action
        return _line(topic, "gap", "", "lookup failed (reason unknown)"), action
    return _line(topic, "gap", "", f"{source} failed: {msg.get('detail', '')}"), action


def run_degrading(feeds, topics, q, style="structured", local_recovery=True):
    lines, actions = [], []
    for topic, source in topics:
        line, action = handle(topic, feeds, source, q, style, local_recovery)
        lines.append(line)
        actions.append((topic, action))
    return lines, actions


def run_aborting(feeds, topics, q, style="structured", local_recovery=True):
    """Anti-pattern: the first failed topic ends the whole workflow."""
    lines = []
    for i, (topic, source) in enumerate(topics):
        report = investigate(feeds[source], q, local_recovery)
        if report.outcome in ("failed", "partial"):
            lines.append(_line(topic, "gap", "", f"workflow stopped: {source} {report.failure_type}"))
            lines += [_line(t, "not_run", "", "never started") for t, _ in topics[i + 1:]]
            return lines
        lines.append(_line(topic, "supported" if report.items else "none_found", "; ".join(report.items) or "none found"))
    return lines


NEEDS_CAVEAT = ("partial", "alternative", "gap", "not_run")


def render(lines: list[dict], annotated: bool = True) -> str:
    out = []
    width = max(len(ln["topic"]) for ln in lines) + 1
    for ln in lines:
        if annotated:
            tag = ln["status"].upper().replace("_", " ")
            body = ln["text"] or "-"
            out.append(f"{ln['topic']:<{width}}| {tag:<12}| {body}" + (f"  [{ln['note']}]" if ln["note"] else ""))
        elif ln["text"]:
            out.append(f"{ln['topic']:<{width}}| {ln['text']}")
    return "\n".join(out)


def caveat_missing(lines: list[dict], annotated: bool) -> list[str]:
    """Topics that need a caveat whose rendered line is absent or does not contain the caveat (its note)."""
    rendered = render(lines, annotated).splitlines()
    missing = []
    for ln in lines:
        if ln["status"] not in NEEDS_CAVEAT:
            continue
        row = next((r for r in rendered if r.startswith(ln["topic"])), None)
        if row is None or ln["note"] not in row:
            missing.append(ln["topic"])
    return missing


def coverage_summary(lines: list[dict]) -> str:
    n = lambda *s: sum(1 for ln in lines if ln["status"] in s)
    return (f"{n('supported', 'none_found')} of {len(lines)} topics fully answered, "
            f"{n('partial', 'alternative')} with caveats, {n('gap', 'not_run')} not answered")
