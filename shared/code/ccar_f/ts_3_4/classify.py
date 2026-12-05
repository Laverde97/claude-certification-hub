"""Task classifier: scores a change request on guide-backed signals and recommends plan mode or direct execution.

TEACHING MODEL. Size alone never reaches the threshold: many files score 2 and the threshold is 3, so a second signal is needed. The SIGNALS are the guide's criteria (many files, several valid approaches, architectural or infrastructure impact,
unclear scope) plus the guide's counter-example (a clear stack trace). The WEIGHTS and the THRESHOLD are teaching choices: the
current documentation states no file count or complexity threshold, so no real tool computes this score.
"""
from __future__ import annotations

from dataclasses import dataclass

PLAN_THRESHOLD = 3            # teaching choice: score at or above this recommends plan mode
MANY_FILES = 10               # teaching choice: from here on "many files" (the guide's example is 45+)
SOME_FILES = 2


@dataclass
class Verdict:
    request_id: str
    score: int
    recommendation: str                      # "plan mode" or "direct execution"
    reasons: list[str]


def _signals(req: dict) -> list[tuple[int, str]]:
    out: list[tuple[int, str]] = []
    n = req["files"]
    if n >= MANY_FILES:
        out.append((2, f"{n} files affected (many)"))
    elif n >= SOME_FILES:
        out.append((1, f"{n} files affected (a few)"))
    else:
        out.append((0, "one file affected"))
    if req["approaches"] >= 2:
        out.append((2, f"{req['approaches']} viable approaches"))
    if req["architectural"]:
        out.append((2, "architectural or infrastructure impact"))
    if not req["scope_clear"]:
        out.append((1, "scope is not clear"))
    if req["stack_trace"]:
        out.append((-2, "a stack trace points at the cause"))
    return out


def classify(req: dict) -> Verdict:
    sig = _signals(req)
    score = sum(w for w, _ in sig)
    rec = "plan mode" if score >= PLAN_THRESHOLD else "direct execution"
    return Verdict(req["id"], score, rec, [f"{w:+d} {why}" for w, why in sig])
