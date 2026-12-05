"""A mock `claude` runner: an interactive run waits for a person, a `-p` run does not.

TEACHING MODEL. Nothing here starts a process. Documented facts it reproduces (D-26, consulted 2026-11-29): `-p` runs
non-interactively with no trust dialog; in a Manual-mode `-p` run a call that needs approval is denied unless a hook or
`--permission-prompt-tool` approves it; `dontAsk` denies every call that would prompt; exit code 0 means success and a
non-zero code a failure; `--output-format json` has the result, the session ID and metadata. Teaching choices: the
job's steps, which of them need approval, exit code 1 for a failure, and that a denied call does not by itself change the
exit code (the documentation does not say what a denial does to it).
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Step:
    tool: str
    target: str
    needs_approval: bool


JOB = (
    Step("Read", "orders/refund.py", False),
    Step("Bash", "run the unit tests", True),
    Step("mcp__inline_comment", "post the findings", True),
)


@dataclass(frozen=True)
class RunConfig:
    print_mode: bool = False          # `-p`
    person_at_terminal: bool = False  # a CI job has nobody to answer a prompt
    permission_mode: str = "manual"   # "manual" or "dontAsk"
    allowed_tools: tuple[str, ...] = ()   # tools named in --allowedTools: no approval needed
    hook_approves: tuple[str, ...] = ()   # tools a PermissionRequest hook (or --permission-prompt-tool) approves
    fail_at: str | None = None        # a step that fails with an error (e.g. a network failure)


@dataclass
class RunResult:
    status: str                       # "completed", "hung" or "failed"
    exit_code: int | None             # None when the job was killed before the process exited
    events: list[str] = field(default_factory=list)
    denied: list[str] = field(default_factory=list)
    done: list[str] = field(default_factory=list)

    @property
    def result_text(self) -> str:
        if self.status == "hung":
            return ""
        if self.denied:
            return f"Finished, but could not run: {', '.join(self.denied)}."
        return "Finished: " + ", ".join(self.done) + "."


JOB_TIMEOUT_SECONDS = 360  # teaching choice: the pipeline's own timeout


def run(config: RunConfig, job=JOB) -> RunResult:
    res = RunResult("completed", 0)
    for s in job:
        label = f"{s.tool}: {s.target}"
        if s.target == config.fail_at:
            res.events.append(f"{label} -> error")
            res.status, res.exit_code = "failed", 1
            return res
        if not s.needs_approval or s.tool in config.allowed_tools:
            res.events.append(f"{label} -> runs" + (" (allowed by --allowedTools)" if s.needs_approval else " (no approval needed)"))
            res.done.append(s.target)
            continue
        if not config.print_mode:
            if config.person_at_terminal:
                res.events.append(f"{label} -> prompt shown, the person approves")
                res.done.append(s.target)
                continue
            res.events.append(f"{label} -> prompt shown, waiting for input that never comes")
            res.events.append(f"job killed by the pipeline timeout after {JOB_TIMEOUT_SECONDS} s")
            res.status, res.exit_code = "hung", None
            return res
        if config.permission_mode == "dontAsk":
            res.events.append(f"{label} -> denied (dontAsk denies every call that would prompt)")
            res.denied.append(s.target)
        elif s.tool in config.hook_approves:
            res.events.append(f"{label} -> approved by the hook, runs")
            res.done.append(s.target)
        else:
            res.events.append(f"{label} -> denied (Manual mode, no hook or prompt tool approved it)")
            res.denied.append(s.target)
    return res


def json_output(res: RunResult, session_id: str = "sess-0001") -> dict:
    """What `--output-format json` would carry in this model: result, session ID and metadata."""
    return {"result": res.result_text, "session_id": session_id, "is_error": res.status != "completed", "total_cost_usd": 0.0412}
