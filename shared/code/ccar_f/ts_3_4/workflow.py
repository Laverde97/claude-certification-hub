"""Combined workflow: an Explore summary feeds plan mode, which feeds direct execution of small, well-scoped steps.

TEACHING MODEL. Documented facts reproduced: plan mode reads, runs exploratory shell commands and writes a plan, and does not edit source
until the plan is approved; the built-in Explore subagent is read-only; a subagent returns only its summary. The step size limit and the
shape of the plan are teaching choices.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .classify import classify
from .fixtures import MIGRATION_GROUPS, SUMMARY_TOKENS

MAX_FILES_PER_STEP = 6       # teaching choice


@dataclass
class ExploreSummary:
    thoroughness: str
    groups: list[tuple[str, int, str]]
    tokens: int = SUMMARY_TOKENS

    @property
    def files(self) -> int:
        return sum(n for _, n, _ in self.groups)


def explore(thoroughness: str = "medium") -> ExploreSummary:
    """Stands for the built-in Explore subagent: read-only, thoroughness quick, medium or very thorough."""
    if thoroughness not in ("quick", "medium", "very thorough"):
        raise ValueError("thoroughness is quick, medium or very thorough")
    return ExploreSummary(thoroughness, list(MIGRATION_GROUPS))


@dataclass
class PlanStep:
    title: str
    files: int
    check: str


@dataclass
class PlanModeSession:
    approved: bool = False
    plan: list[PlanStep] = field(default_factory=list)
    log: list[str] = field(default_factory=list)

    def act(self, action: str, target: str) -> str:
        """Actions: read, shell-explore, write-plan are allowed in plan mode; edit is denied until the plan is approved."""
        if action in ("read", "shell-explore", "write-plan"):
            self.log.append(f"{action} {target}: allowed")
            return "allowed"
        if action == "edit":
            if self.approved:
                self.log.append(f"edit {target}: allowed")
                return "allowed"
            self.log.append(f"edit {target}: denied until the plan is approved")
            return "denied"
        raise ValueError(f"unknown action {action}")

    def approve(self) -> None:
        self.approved = True


def make_plan(summary: ExploreSummary) -> list[PlanStep]:
    """Break each group into steps of at most MAX_FILES_PER_STEP files, each with its own check."""
    steps: list[PlanStep] = []
    for name, n, note in summary.groups:
        parts = -(-n // MAX_FILES_PER_STEP)
        base, extra = divmod(n, parts)
        for i in range(parts):
            size = base + (1 if i < extra else 0)
            steps.append(PlanStep(f"{name} ({i + 1}/{parts})", size, f"run the tests for {name}; {note}"))
    return steps


def step_request(step: PlanStep) -> dict:
    """A plan step seen as a change request: one approach, clear scope, a few files."""
    return {"id": step.title, "files": step.files, "approaches": 1, "architectural": False, "scope_clear": True, "stack_trace": False}


def execute(session: PlanModeSession) -> list[tuple[str, str]]:
    """Run the approved plan, one step at a time, directly. Returns (step, recommendation) for each."""
    out = []
    for s in session.plan:
        session.act("edit", s.title)
        out.append((s.title, classify(step_request(s)).recommendation))
    return out
