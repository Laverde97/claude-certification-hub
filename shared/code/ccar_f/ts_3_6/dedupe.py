"""De-duplication across commits: prior findings in context against none, and a poster that compares line numbers.

TEACHING MODEL. A pull request gets three commits. At each one a mock reviewer lists the issues present in the code. The
guide teaches passing earlier findings back so that only new or unfixed problems are raised; the
documentation states neither (D-26). The fingerprint (a stable id per issue), the three commits, and the posting policy
(new issues get an inline comment, still-unaddressed ones one line in a summary) are teaching choices.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Issue:
    fp: str       # fingerprint: stable across commits, independent of the line number
    path: str
    body: str


@dataclass(frozen=True)
class Found:
    fp: str
    path: str
    line: int
    body: str
    status: str   # "new" or "unaddressed" ("unaddressed" is only possible when prior findings were in context)


I1 = Issue("refund-rounding", "orders/refund.py", "Refund rounded down per line")
I2 = Issue("export-null", "orders/export.py", "Null customer name raises in the export")
I3 = Issue("refund-auth", "orders/refund.py", "Caller ownership of the order is not checked")
I4 = Issue("export-path", "orders/export.py", "Output directory is hard-coded")
I5 = Issue("refund-currency", "orders/refund.py", "Currency is assumed to have two decimals")

# (issue, line at that commit): a commit that adds lines above an issue moves it.
COMMITS: list[tuple[str, list[tuple[Issue, int]]]] = [
    ("commit 1", [(I1, 12), (I2, 6), (I3, 20)]),
    ("commit 2", [(I2, 9), (I3, 20), (I4, 30)]),            # I1 fixed; I2 moved down 3 lines; I4 introduced
    ("commit 3", [(I3, 20), (I4, 30), (I5, 41)]),           # I2 fixed; I5 introduced
]


def review(present: list[tuple[Issue, int]], prior: list[Found] | None) -> list[Found]:
    """What the reviewer reports. With no prior findings it cannot tell new from old, so everything is "new"."""
    seen = {f.fp for f in prior or []}
    return [Found(i.fp, i.path, line, i.body, "unaddressed" if i.fp in seen else "new") for i, line in present]


@dataclass
class Tally:
    posted: list[tuple[str, str, int]]   # (commit, fp, line) of every inline comment
    duplicates: int
    reminders: int                       # summary lines for still-unaddressed issues

    @property
    def total(self) -> int:
        return len(self.posted)


def simulate(strategy: str) -> Tally:
    """strategy: 'none' (post everything), 'line' (poster skips a comment on an already commented path:line) or 'prior' (prior findings in context)."""
    posted: list[tuple[str, str, int]] = []
    ever_fp: set[str] = set()
    seen_lines: set[tuple[str, int]] = set()
    prior: list[Found] = []
    dup = rem = 0
    for name, present in COMMITS:
        found = review(present, prior if strategy == "prior" else None)
        for f in found:
            if strategy == "prior" and f.status == "unaddressed":
                rem += 1
                continue
            if strategy == "line" and (f.path, f.line) in seen_lines:
                continue
            if f.fp in ever_fp:
                dup += 1
            ever_fp.add(f.fp)
            seen_lines.add((f.path, f.line))
            posted.append((name, f.fp, f.line))
        prior = found
    return Tally(posted, dup, rem)
