"""Severity criteria: two mock classifiers with and without a concrete code example per level.

TEACHING MODEL (an illustrative assumption, not a measurement). Each finding carries an "impact" figure from 0 to 10 that
both classifiers perceive identically. What differs is where each draws the lines between levels:
  - with only an adjective per level ("critical = very serious"), each classifier draws its own lines (A is severe, B is
    lenient) and the lines also drift a little from run to run;
  - with one concrete code example per level, both classifiers place a finding with the nearest example, so they share
    the lines, and the run-to-run drift is much smaller.
The impact figures, the personal thresholds and the drift values are teaching choices, picked to be readable.
"""
from __future__ import annotations

from dataclasses import dataclass

LEVELS = ("low", "medium", "high", "critical")


@dataclass(frozen=True)
class Finding:
    fid: str
    code: str
    impact: float       # perceived impact, 0-10 (a teaching choice)
    team_level: str     # the level the team's rubric gives it


# One concrete example per level (the anchors). Their impact figures define the shared lines.
EXAMPLES: dict[str, Finding] = {
    "critical": Finding("e-critical", 'query = "SELECT * FROM users WHERE id = " + request.args["id"]   # public endpoint', 9.0, "critical"),
    "high": Finding("e-high", "balance -= amount   # no check that amount <= balance", 7.0, "high"),
    "medium": Finding("e-medium", "except Exception: pass   # the failure of a payment retry is swallowed", 5.0, "medium"),
    "low": Finding("e-low", 'log.info("saved order %s", order_id_old)   # wrong variable in a log line', 2.0, "low"),
}

FINDINGS: tuple[Finding, ...] = (
    Finding("f01", "open(base + request.args['name'])   # path from a public request", 8.6, "critical"),
    Finding("f02", "token = os.environ['TOKEN']; log.debug(token)", 8.2, "critical"),
    Finding("f03", "if user.role != 'admin': return   # inverted check on an internal tool", 7.6, "high"),
    Finding("f04", "total = sum(prices) - discount   # discount can exceed the total", 6.8, "high"),
    Finding("f05", "page = items[start:end - 1]   # drops the last item", 6.1, "high"),
    Finding("f06", "cache[key] = value   # no expiry, grows with every user", 5.4, "medium"),
    Finding("f07", "return None   # caller does not check for None, but only in an error path", 4.6, "medium"),
    Finding("f08", "assert amount > 0   # stripped when Python runs with -O", 4.2, "medium"),
    Finding("f09", "except KeyError: continue   # hides a missing optional field", 3.6, "medium"),
    Finding("f10", "print('debug', row)   # left in a batch job's output", 2.8, "low"),
    Finding("f11", "x = x   # no-op line left after a refactor", 1.8, "low"),
    Finding("f12", "log.warn('retrying')   # message lacks the attempt number", 1.4, "low"),
)

# Without examples: each classifier's own lines (below the first line = low, ..., above the last = critical).
PERSONAL = {"A": (2.5, 4.5, 6.5), "B": (3.5, 6.0, 8.5)}
# Run-to-run drift added to every line (no examples), and the same drift scaled down when examples anchor the lines.
DRIFT = (0.0, 0.7, -0.7)
ANCHORED_DRIFT_SCALE = 0.2


def anchor_lines() -> tuple[float, float, float]:
    xs = [EXAMPLES[lv].impact for lv in LEVELS]
    return tuple((xs[i] + xs[i + 1]) / 2 for i in range(3))  # type: ignore[return-value]


def classify(f: Finding, who: str, run: int, with_examples: bool) -> str:
    drift = DRIFT[run]
    lines = anchor_lines() if with_examples else PERSONAL[who]
    shift = drift * (ANCHORED_DRIFT_SCALE if with_examples else 1.0)
    below = sum(f.impact >= t + shift for t in lines)
    return LEVELS[below]


def agreement(a: list[str], b: list[str]) -> float:
    return sum(x == y for x, y in zip(a, b)) / len(a)


def labels(who: str, run: int, with_examples: bool) -> list[str]:
    return [classify(f, who, run, with_examples) for f in FINDINGS]


def between_classifiers(with_examples: bool, run: int = 0) -> float:
    return agreement(labels("A", run, with_examples), labels("B", run, with_examples))


def across_runs(with_examples: bool, who: str = "A") -> float:
    base = labels(who, 0, with_examples)
    others = [labels(who, r, with_examples) for r in (1, 2)]
    return sum(agreement(base, o) for o in others) / len(others)


def with_rubric(with_examples: bool, who: str = "A", run: int = 0) -> float:
    return agreement(labels(who, run, with_examples), [f.team_level for f in FINDINGS])
