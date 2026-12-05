"""A migration script (legacy rows to a new schema) with a test suite written BEFORE the implementation.

TEACHING MODEL. `migrate_rows` is real code whose behaviour depends on a configuration (`cfg`): the configuration stands for
the implementer's current choices. The suite is real too: it runs the code and reports what it saw. A performance budget
counts comparisons, not seconds, so the result is the same on every machine.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .fixtures import PERF_BUDGET, PERF_ROWS, PERF_UNIQUE

FIRST_ATTEMPT = {"phone_null": "crash", "balance_null": "crash", "balance_blank": "crash", "dedupe": "scan", "dedupe_key": "lower"}


@dataclass
class Counter:
    comparisons: int = 0


def _phone(raw, cfg):
    if raw is None and cfg["phone_null"] != "crash":
        return None if cfg["phone_null"] == "null" else ""
    digits = "".join(ch for ch in raw if ch.isdigit())            # raises TypeError when raw is None
    return ("+" if raw.strip().startswith("+") else "") + digits


def _cents(raw, cfg):
    if raw is None and cfg["balance_null"] == "zero":
        return 0
    if raw == "" and cfg["balance_blank"] == "zero":
        return 0
    return int(round(float(raw) * 100))                           # TypeError for None, ValueError for ""


def migrate_row(row: dict, cfg: dict) -> dict:
    return {"login": row["login"].strip(), "name": " ".join(row["name"].split()).title(), "phone": _phone(row["phone"], cfg),
            "balance_cents": _cents(row["balance"], cfg)}


def migrate_rows(rows: list[dict], cfg: dict, counter: Counter) -> list[dict]:
    """Migrate every row and keep the first row of each login."""
    kept: list[dict] = []
    index: dict[str, dict] = {}
    for row in rows:
        new = migrate_row(row, cfg)
        if cfg["dedupe"] == "scan":
            for other in kept:
                counter.comparisons += 1
                if other["login"].lower() == new["login"].lower():
                    break
            else:
                kept.append(new)
        else:
            counter.comparisons += 1
            key = new["login"].lower() if cfg["dedupe_key"] == "lower" else new["login"]
            if key not in index:
                index[key] = new
                kept.append(new)
    return kept


def row(login="ana-01", name="ana pérez", phone="+57 300-123-4567", balance="12.50") -> dict:
    return {"login": login, "name": name, "phone": phone, "balance": balance}


def perf_rows() -> list[dict]:
    return [row(login=f"user{i % PERF_UNIQUE}") for i in range(PERF_ROWS)]


@dataclass
class Result:
    name: str
    kind: str                 # expected, edge or performance
    area: str                 # which part of the implementation the test is about
    passed: bool
    given: str
    expected: object
    actual: object = field(default=None)

    def line(self) -> str:
        return f"{self.kind}/{self.name}: given {self.given}; expected {self.expected!r}; actual {self.actual}"


def _field_test(name, kind, area, given, rows, key, expected):
    def run(cfg):
        try:
            actual = migrate_rows(rows, cfg, Counter())[0][key]
        except Exception as exc:  # the report shows what happened, as a test runner would
            return Result(name, kind, area, False, given, expected, f"raises {type(exc).__name__}")
        return Result(name, kind, area, actual == expected, given, expected, repr(actual))
    return run


def _dedupe_case(cfg):
    rows = [row(login="Ana-01"), row(login="ana-01")]
    n = len(migrate_rows(rows, cfg, Counter()))
    return Result("duplicates-ignore-login-case", "expected", "dedupe_case", n == 1, "logins differing only in case", 1, f"{n} rows kept")


def _budget(cfg):
    counter = Counter()
    n = len(migrate_rows(perf_rows(), cfg, counter))
    ok = n == PERF_UNIQUE and counter.comparisons <= PERF_BUDGET
    actual = f"{n} rows kept, {counter.comparisons:,} comparisons" + ("" if counter.comparisons <= PERF_BUDGET else f" (over the budget of {PERF_BUDGET:,})")
    return Result("dedupe-within-budget", "performance", "dedupe_budget", ok, f"{PERF_ROWS} rows, {PERF_UNIQUE} distinct logins",
                  f"{PERF_UNIQUE} rows kept, at most {PERF_BUDGET:,} comparisons", actual)


SUITE = [
    _field_test("trims-and-title-cases-the-name", "expected", "name", "name '  ana   pérez '", [row(name="  ana   pérez ")], "name", "Ana Pérez"),
    _field_test("keeps-the-phone-prefix", "expected", "phone", "phone '+57 300-123-4567'", [row()], "phone", "+573001234567"),
    _field_test("converts-the-balance-to-cents", "expected", "balance", "balance '12.50'", [row()], "balance_cents", 1250),
    _field_test("missing-phone-becomes-null", "edge", "phone_null", "phone None", [row(phone=None)], "phone", None),
    _field_test("missing-balance-becomes-zero", "edge", "balance_null", "balance None", [row(balance=None)], "balance_cents", 0),
    _field_test("blank-balance-becomes-zero", "edge", "balance_blank", "balance ''", [row(balance="")], "balance_cents", 0),
    _dedupe_case,
    _budget,
]


def run_suite(cfg: dict) -> list[Result]:
    return [t(cfg) for t in SUITE]
