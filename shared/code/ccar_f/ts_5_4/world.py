"""Invented repositories for exploration exercises. Plain text in memory; no file system, no network.

A world is a set of source files plus the questions an explorer must answer about them.
Every file defines one entity on a line such as `class Name:  # what it does`, followed by filler
lines that make the file expensive to read, the way real files are.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

FILLER_LINES = 30
ENTITY = re.compile(r"^(?:class|JOB) (\w+)", re.M)


@dataclass(frozen=True)
class Question:
    qid: str
    text: str
    terms: tuple[str, ...]   # words that identify the right file: the more of them a file matches, the better
    key: str                 # "path::Entity": the finding that answers the question
    topic: str               # used by the generic fallback answer


@dataclass
class World:
    name: str
    files: dict[str, str]
    questions: list[Question]
    areas: dict[str, tuple[tuple[str, ...], str]]   # area -> (broad terms that hit several files, key of its main entity)
    version: str = "r41"


def _file(path: str, kind: str, name: str, doc: str, mentions: str = "") -> str:
    """One file: a definition line, an optional comment that mentions another entity, then filler."""
    head = f'"""{path}"""\n{kind} {name}:  # {doc}\n'
    body = "".join(f'    audit.append("{name}: checkpoint {k} reached, state saved")\n' for k in range(1, FILLER_LINES + 1))
    return head + (f"    # {mentions}\n" if mentions else "") + body


def ferry_world() -> World:
    spec = [
        ("bookings/cart.py", "CartSession", "keeps the passengers a customer picked before payment"),
        ("bookings/holds.py", "SeatHoldReaper", "expires seat holds that nobody paid for after twelve minutes"),
        ("fares/calculator.py", "FareCalculator", "applies the base fare, the child discount and the senior discount"),
        ("fares/surcharges.py", "FuelSurcharge", "adds the fuel surcharge by route class", "starts from the total of FareCalculator"),
        ("legacy/old_fares.py", "LegacyFareTable", "old fare table; the child discount and the senior discount moved out in 2019"),
        ("notify/sms.py", "SmsGateway", "sends delay notices by text message", "NightlyJobs asks it for the morning digest"),
        ("ops/boarding_list.py", "BoardingListExporter", "writes the boarding list for the port authority"),
        ("ops/scheduler.py", "NightlyJobs", "runs SeatHoldReaper and BoardingListExporter each night"),
        ("payments/ledger.py", "PaymentLedger", "records each payment and each reversal line", "reads fares through FareCalculator"),
    ]
    files = {row[0]: _file(row[0], "class", row[1], row[2], *row[3:]) for row in spec}
    qs = [
        Question("Q1", "Which class expires unpaid seat holds?", ("seat holds", "expires"), "bookings/holds.py::SeatHoldReaper", "seat holds"),
        Question("Q2", "Where are the child and senior discounts applied?", ("child discount", "senior discount"), "fares/calculator.py::FareCalculator", "fare discounts"),
        Question("Q3", "Which class adds the fuel surcharge?", ("fuel surcharge",), "fares/surcharges.py::FuelSurcharge", "surcharges"),
        Question("Q4", "What sends delay notices to customers?", ("delay notices",), "notify/sms.py::SmsGateway", "delay notices"),
        Question("Q5", "Who writes the boarding list for the port authority?", ("boarding list", "port authority"), "ops/boarding_list.py::BoardingListExporter", "boarding list"),
        Question("Q6", "Which class keeps a customer's chosen passengers before payment?", ("passengers", "before payment"), "bookings/cart.py::CartSession", "the cart"),
        Question("Q7", "What records payments and reversals?", ("payment", "reversal"), "payments/ledger.py::PaymentLedger", "payments"),
        Question("Q8", "What triggers the nightly jobs?", ("each night",), "ops/scheduler.py::NightlyJobs", "scheduling"),
    ]
    areas = {
        "bookings": (("seat",), "bookings/holds.py::SeatHoldReaper"),
        "fares": (("fare",), "fares/calculator.py::FareCalculator"),
        "ops": (("night",), "ops/scheduler.py::NightlyJobs"),
        "notify": (("delay",), "notify/sms.py::SmsGateway"),
        "payments": (("payment",), "payments/ledger.py::PaymentLedger"),
    }
    return World("ferry ticketing", files, qs, areas)


def warehouse_world() -> World:
    """A different setting for the transfer exercise: nightly job logs of a warehouse system."""
    spec = [
        ("jobs/compaction.log", "NightlyCompaction", "merges small stock files; last run finished late"),
        ("jobs/labels.log", "LabelPrinter", "prints pallet labels; fails when the printer queue is full"),
        ("jobs/reorder.log", "ReorderPlanner", "builds supplier orders from low stock; skipped on holidays"),
        ("jobs/returns.log", "ReturnsSorter", "sorts returned parcels by condition"),
        ("jobs/shelf_audit.log", "ShelfAudit", "counts shelves and flags mismatches over two units"),
        ("jobs/temperature.log", "ColdRoomMonitor", "records cold room temperature every five minutes"),
    ]
    files = {p: _file(p, "JOB", n, d) for p, n, d in spec}
    qs = [
        Question("L1", "Which job fails when the printer queue is full?", ("printer queue",), "jobs/labels.log::LabelPrinter", "label printing"),
        Question("L2", "Which job flags shelf count mismatches?", ("mismatches",), "jobs/shelf_audit.log::ShelfAudit", "shelf counts"),
        Question("L3", "Which job is skipped on holidays?", ("holidays",), "jobs/reorder.log::ReorderPlanner", "reordering"),
        Question("L4", "Which job records cold room temperature?", ("cold room",), "jobs/temperature.log::ColdRoomMonitor", "cold storage"),
        Question("L5", "Which job last finished late?", ("finished late",), "jobs/compaction.log::NightlyCompaction", "compaction"),
        Question("L6", "Which job sorts returned parcels?", ("returned parcels",), "jobs/returns.log::ReturnsSorter", "returns"),
    ]
    return World("warehouse job logs", files, qs, {})


def words(text: str) -> int:
    return len(text.split())


def entity_of(text: str) -> str | None:
    m = ENTITY.search(text)
    return m.group(1) if m else None


def grep(world: World, terms: tuple[str, ...]) -> list[tuple[str, int, str]]:
    """Lines containing any term, as (path, line number, line), in path order."""
    hits = []
    for path in sorted(world.files):
        for n, line in enumerate(world.files[path].splitlines(), 1):
            if any(t in line for t in terms):
                hits.append((path, n, line.strip()))
    return hits


def rank_files(world: World, terms: tuple[str, ...]) -> list[str]:
    """Files ordered by how many distinct terms they match, then by total hits, then by path."""
    score: dict[str, tuple[int, int]] = {}
    for path, _, line in grep(world, terms):
        distinct = {t for t in terms if t in world.files[path]}
        score[path] = (len(distinct), score.get(path, (0, 0))[1] + 1)
    return sorted(score, key=lambda p: (-score[p][0], -score[p][1], p))
