"""Transformation spec: a prose request has several plausible readings; input/output examples remove the ones they contradict.

TEACHING MODEL. The "implementer" is a stand-in for any reader of a prose request: it holds every plausible reading of the
prose and keeps the readings that reproduce every example. The twelve readings are a teaching choice (three small decisions
that the sentence leaves open); a real model does not enumerate readings. What the model measures is real: how many
readings stay consistent after each example, and what the survivors do on inputs nobody showed.
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass

TITLES = ("Dr.", "Dra.", "Mr.", "Ms.")
PARTICLES = ("de", "la", "del", "van", "von")
PROSE = "Rewrite each name in the form 'Surname, Given names'."


@dataclass(frozen=True)
class Reading:
    title: str      # "keep" the title in the given names, or "drop" it
    surname: str    # "last" token, "particles" (last token plus the particles before it), or "last-two" tokens
    case: str       # "keep" the case as written, or "title" case (particles stay lower case)

    @property
    def label(self) -> str:
        return f"title={self.title}, surname={self.surname}, case={self.case}"


def all_readings() -> list[Reading]:
    return [Reading(t, s, c) for t, s, c in itertools.product(("keep", "drop"), ("last", "particles", "last-two"), ("keep", "title"))]


def _case(token: str, reading: Reading) -> str:
    if reading.case == "keep" or token in TITLES:
        return token
    return token.lower() if token.lower() in PARTICLES else token.capitalize()


def apply(reading: Reading, raw: str) -> str:
    tokens = raw.split()
    title = [tokens.pop(0)] if tokens and tokens[0] in TITLES else []
    if len(tokens) == 1:
        return _case(tokens[0], reading)
    if reading.surname == "last-two" and len(tokens) >= 3:
        cut = len(tokens) - 2
    elif reading.surname == "particles":
        cut = len(tokens) - 1
        while cut > 1 and tokens[cut - 1].lower() in PARTICLES:
            cut -= 1
    else:
        cut = len(tokens) - 1
    given = (title if reading.title == "keep" else []) + tokens[:cut]
    return f"{' '.join(_case(t, reading) for t in tokens[cut:])}, {' '.join(_case(t, reading) for t in given)}"


def prose_ok(output: str) -> bool:
    """What the prose itself can check: the output has the shape 'Surname, Given names'."""
    head, sep, tail = output.partition(", ")
    return bool(sep and head and tail)


def consistent(readings: list[Reading], examples: list[tuple[str, str]]) -> list[Reading]:
    return [r for r in readings if all(apply(r, i) == o for i, o in examples)]


def held_out_accuracy(readings: list[Reading], target: Reading, held_out: list[str]) -> float:
    """Mean, over the readings, of the share of unseen inputs on which the reading agrees with the intended one."""
    if not readings:
        return 0.0
    hits = [sum(apply(r, h) == apply(target, h) for h in held_out) / len(held_out) for r in readings]
    return round(sum(hits) / len(hits), 2)


def memoriser(examples: list[tuple[str, str]], raw: str) -> str:
    """The fallback when no reading explains every example: copy the examples, and return anything else unchanged."""
    return dict(examples).get(raw, raw)
