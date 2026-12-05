"""Rework cost model: direct execution against plan-then-execute for one task.

TEACHING MODEL, in abstract "edit units" (one unit = the cost of changing one file). Assumptions, all teaching choices:
- A wrong approach is noticed after a third of the files (`wasted`), which are then reverted and redone: the extra cost is 2 * wasted
  and the whole job is done again with the right approach.
- Planning costs 4 units of review plus 0.2 units per file read while exploring; afterwards the approach is right.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

REVIEW_UNITS = 4.0
READ_UNITS_PER_FILE = 0.2


def wasted_files(files: int) -> int:
    return math.ceil(files / 3)


def plan_cost(files: int) -> float:
    return round(files + REVIEW_UNITS + READ_UNITS_PER_FILE * files, 2)


def direct_cost(files: int, p_wrong: float) -> float:
    """Expected cost: the job, plus the wasted and reverted edits when the first approach is wrong."""
    return round(files + p_wrong * 2 * wasted_files(files), 2)


def break_even(files: int) -> float:
    """Probability of a wrong first approach above which planning is cheaper. A value above 1 means planning never pays."""
    return round((REVIEW_UNITS + READ_UNITS_PER_FILE * files) / (2 * wasted_files(files)), 2)


@dataclass
class Comparison:
    task_id: str
    files: int
    p_wrong: float
    direct: float
    plan: float
    break_even: float
    cheaper: str


def compare(task_id: str, files: int, p_wrong: float) -> Comparison:
    d, p = direct_cost(files, p_wrong), plan_cost(files)
    return Comparison(task_id, files, p_wrong, d, p, break_even(files), "plan" if p < d else "direct")
