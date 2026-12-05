"""Batching or sequential fixing: issues that share a setting interact; issues that do not can be fixed one at a time.

TEACHING MODEL. A "codebase" is a handful of settings. An issue is a check over the settings it touches. A fix changes as few
of the touched settings as possible, and among equal choices takes the first in domain order. That mimics a fix made with
only one issue in view. Settings, issues and the fixing rule are teaching choices; a real codebase has no such tidy settings.
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass
from typing import Callable

from .fixtures import DOMAINS, INITIAL


@dataclass(frozen=True)
class Issue:
    key: str
    title: str
    touches: tuple[str, ...]
    check: Callable[[dict], bool]


ISSUES = [
    Issue("A", "Orders are duplicated after a timeout", ("retries", "idempotency"), lambda s: s["retries"] == 0 or s["idempotency"] == "on"),
    Issue("B", "Checkout gives up after one dropped connection", ("retries",), lambda s: s["retries"] >= 3),
    Issue("C", "Logs are flooded with debug lines", ("log_level",), lambda s: s["log_level"] == "info"),
    Issue("D", "Exported dates use the US format", ("date_format",), lambda s: s["date_format"] == "iso"),
    Issue("E", "The scheduler runs on server-local time", ("timezone",), lambda s: s["timezone"] == "utc"),
]
BY_KEY = {i.key: i for i in ISSUES}


def failing(state: dict, issues=ISSUES) -> list[str]:
    return [i.key for i in issues if not i.check(state)]


def clusters(issues=ISSUES) -> list[list[str]]:
    """Connected components of the interaction graph: two issues are linked when they touch a common setting."""
    parent = {i.key: i.key for i in issues}

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x
    for a, b in itertools.combinations(issues, 2):
        if set(a.touches) & set(b.touches):
            parent[find(a.key)] = find(b.key)
    groups: dict[str, list[str]] = {}
    for i in issues:
        groups.setdefault(find(i.key), []).append(i.key)
    return list(groups.values())


def edges(issues=ISSUES) -> list[tuple[str, str, str]]:
    return [(a.key, b.key, ", ".join(sorted(set(a.touches) & set(b.touches)))) for a, b in itertools.combinations(issues, 2) if set(a.touches) & set(b.touches)]


def solve(state: dict, keys: list[str], issues=ISSUES) -> dict:
    """Change as few of the touched settings as possible so that every listed issue passes; ties go to the first assignment in domain order."""
    by_key = {i.key: i for i in issues}
    knobs = sorted({k for key in keys for k in by_key[key].touches}, key=list(DOMAINS).index)
    best = None
    for combo in itertools.product(*(DOMAINS[k] for k in knobs)):
        trial = {**state, **dict(zip(knobs, combo))}
        if all(by_key[key].check(trial) for key in keys):
            n = sum(trial[k] != state[k] for k in knobs)
            if best is None or n < best[0]:
                best = (n, trial)
    if best is None:
        raise ValueError(f"issues {keys} cannot be satisfied together")
    return best[1]


@dataclass
class Step:
    message: int
    fixed: list[str]
    changes: list[tuple[str, object, object]]
    regressions: list[str]
    failing_after: list[str]


@dataclass
class Outcome:
    steps: list[Step]
    state: dict
    issues: list = None  # the issues this run was asked to fix

    @property
    def edits(self) -> int:
        return sum(len(s.changes) for s in self.steps)

    @property
    def regressions(self) -> int:
        return sum(len(s.regressions) for s in self.steps)

    @property
    def churn(self) -> int:
        """Edits to a setting that had already been edited: work that later messages overwrote."""
        return self.edits - len({k for s in self.steps for k, _, _ in s.changes})

    @property
    def solved(self) -> bool:
        return not failing(self.state, self.issues)


def _step(state: dict, keys: list[str], n: int, issues=ISSUES) -> tuple[dict, Step]:
    before_ok = {i.key for i in issues if i.check(state)}
    new = solve(state, keys, issues)
    changes = [(k, state[k], new[k]) for k in state if state[k] != new[k]]
    after = failing(new, issues)
    return new, Step(n, keys, changes, sorted(before_ok & set(after)), after)


def sequential(issues=ISSUES, max_messages: int = 6) -> Outcome:
    """One issue per message. After each message the first issue that still fails is reported next (a person re-checks and reports)."""
    state, steps = dict(INITIAL), []
    while failing(state, issues) and len(steps) < max_messages:
        state, step = _step(state, [failing(state, issues)[0]], len(steps) + 1, issues)
        steps.append(step)
    return Outcome(steps, state, list(issues))


def by_cluster(issues=ISSUES) -> Outcome:
    """One message per cluster of interacting issues, each cluster fixed together."""
    state, steps = dict(INITIAL), []
    for group in clusters(issues):
        state, step = _step(state, group, len(steps) + 1, issues)
        steps.append(step)
    return Outcome(steps, state, list(issues))


def all_at_once(issues=ISSUES) -> Outcome:
    state, step = _step(dict(INITIAL), [i.key for i in issues], 1, issues)
    return Outcome([step], state, list(issues))


def recommend(issues=ISSUES) -> list[tuple[list[str], str]]:
    return [(g, "one message for the whole cluster" if len(g) > 1 else "its own message, in any order") for g in clusters(issues)]
