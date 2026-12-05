"""Local recovery inside a subagent, and what it hands to the coordinator (teaching model).

The subagent runs a batch of calls. A transient failure is retried locally, within a budget, and
the coordinator never sees it. What cannot be resolved locally is propagated with the partial
results, the failure's own category and what was attempted, so the coordinator can decide.
How the coordinator acts on this is TS 1.2 and TS 5.3; this module covers the response shape.
"""
from __future__ import annotations

from .agent import decide
from .errors import parse


def run_batch(server, tool: str, arg_name: str, values: list[str]) -> dict:
    results, unresolved = [], []
    for value in values:
        attempts, attempt = [], 0
        while True:
            attempt += 1
            result = server.call(tool, {arg_name: value})
            decision = decide(result, attempt)
            is_error, payload = parse(result)
            attempts.append({"attempt": attempt, "outcome": payload["errorCategory"] if is_error else "ok"})
            if decision.action != "retry":
                break
        if is_error:
            unresolved.append({"input": value, "errorCategory": payload["errorCategory"], "isRetryable": payload["isRetryable"],
                               "description": payload["description"], "attempted": attempts})
        else:
            results.append({"input": value, "attempts": attempt})
    status = "complete" if not unresolved else "partial"
    return {"status": status, "completed": results, "unresolved": unresolved, "coverage": f"{len(results)} of {len(values)}"}


def abort_on_first_error(server, tool: str, arg_name: str, values: list[str]) -> dict:
    """Anti-pattern: one failure discards the work that succeeded."""
    done = []
    for value in values:
        if server.call(tool, {arg_name: value})["isError"]:
            return {"status": "failed", "completed": [], "unresolved": [], "coverage": f"0 of {len(values)}"}
        done.append(value)
    return {"status": "complete", "completed": done, "unresolved": [], "coverage": f"{len(done)} of {len(values)}"}


def swallow_failures(server, tool: str, arg_name: str, values: list[str]) -> dict:
    """Anti-pattern: failures disappear, so the result looks complete."""
    done = [v for v in values if not server.call(tool, {arg_name: v})["isError"]]
    return {"status": "complete", "completed": done, "unresolved": [], "coverage": f"{len(done)} of {len(values)}"}
