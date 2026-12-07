"""Invented extraction streams for the TS 5.5 teaching model. Everything here is made up.

A record stands for one extracted field of one document: which kind of document it came from, which field, the
confidence the (simulated) extractor reported, and whether the value was in fact right. In real life "was it right"
is known only after a person labels the record; the code below uses it only through explicit labelling steps.
"""
from __future__ import annotations

from dataclasses import dataclass, field


class Rng:
    """A small linear congruential generator, so results do not depend on the Python version."""

    def __init__(self, seed: int) -> None:
        self.state = (seed * 2654435761 + 12345) % 2**32

    def random(self) -> float:
        self.state = (1664525 * self.state + 1013904223) % 2**32
        return self.state / 2**32

    def shuffle(self, items: list) -> None:
        for i in range(len(items) - 1, 0, -1):
            j = int(self.random() * (i + 1))
            items[i], items[j] = items[j], items[i]


@dataclass(frozen=True)
class Record:
    rid: int
    week: int
    doc_type: str
    field: str
    template: str
    conf: float
    correct: bool
    conflict: bool

    @property
    def segment(self) -> tuple[str, str]:
        return (self.doc_type, self.field)


@dataclass
class World:
    name: str
    # doc_type -> (share of volume, {field: (accuracy, reports high confidence even when wrong)})
    types: dict[str, tuple[float, dict[str, tuple[float, bool]]]]
    conflict_rate: float = 0.02
    conflict_accuracy: float = 0.50
    drift: tuple[int, str, str, float] | None = None   # (first week, doc type, field, accuracy of the new template)
    unit: str = "records"


def generate(world: World, n: int, week: int, seed: int) -> list[Record]:
    rng = Rng(seed)
    out: list[Record] = []
    kinds = list(world.types)
    for i in range(n):
        u_type, u_field, u_tmpl, u_conf, u_ok, u_conflict = (rng.random() for _ in range(6))
        acc_share, doc_type = 0.0, kinds[-1]
        for k in kinds:
            acc_share += world.types[k][0]
            if u_type < acc_share:
                doc_type = k
                break
        fields = list(world.types[doc_type][1])
        fname = fields[min(int(u_field * len(fields)), len(fields) - 1)]
        accuracy, overconfident = world.types[doc_type][1][fname]
        template = "v1"
        if world.drift and week >= world.drift[0] and doc_type == world.drift[1] and u_tmpl < 0.5:
            template = "v2"
            if fname == world.drift[2]:
                accuracy, overconfident = world.drift[3], True
        conflict = u_conflict < world.conflict_rate
        if conflict:
            accuracy = min(accuracy, world.conflict_accuracy)
        correct = u_ok < accuracy
        if correct:
            conf = (0.70 if overconfident else 0.80) + (0.29 if overconfident else 0.19) * u_conf
        elif overconfident or conflict:
            conf = 0.82 + 0.17 * u_conf
        else:
            conf = 0.45 + 0.48 * u_conf
        out.append(Record(week * 100000 + i, week, doc_type, fname, template, round(conf, 2), correct, conflict))
    return out


def tenancy_world(drift: bool = False) -> World:
    """Tenancy paperwork: three kinds of document, each with its own fields."""
    return World(
        "tenancy paperwork",
        {
            "lease": (0.64, {"monthly_rent": (0.985, False), "deposit": (0.98, False), "start_date": (0.98, False), "tenant_name": (0.99, False)}),
            "utility_bill": (0.30, {"amount_due": (0.96, False), "due_date": (0.95, False), "account_holder": (0.96, False)}),
            "handwritten_receipt": (0.06, {"amount_paid": (0.94, False), "paid_on": (0.62, True), "payer": (0.93, False)}),
        },
        drift=(3, "lease", "deposit", 0.55) if drift else None,
    )


def claims_world() -> World:
    """A different setting for the transfer exercise: warranty claims arriving through three channels."""
    return World(
        "warranty claims",
        {
            "web_form": (0.55, {"product_code": (0.99, False), "purchase_date": (0.97, False), "defect_class": (0.93, False)}),
            "email": (0.35, {"product_code": (0.96, False), "purchase_date": (0.94, False), "defect_class": (0.88, False)}),
            "call_transcript": (0.10, {"product_code": (0.90, False), "purchase_date": (0.58, True), "defect_class": (0.80, False)}),
        },
        unit="claims",
    )
