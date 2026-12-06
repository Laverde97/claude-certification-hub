"""Several matches from a lookup: pick by heuristic (wrong) or ask for another identifier (right)."""
from __future__ import annotations


def pick_first(matches: list[dict]) -> dict:
    return matches[0]


def pick_newest_lease(matches: list[dict]) -> dict:
    return max(matches, key=lambda t: t["lease"])


def discriminating_fields(matches: list[dict], candidates: tuple[str, ...] = ("unit", "building", "lease")) -> list[str]:
    """Fields whose value differs between every pair of matches: any of them ends the ambiguity."""
    return [f for f in candidates if len({m[f] for m in matches}) == len(matches)]


def narrow(matches: list[dict], **given: str) -> list[dict]:
    return [m for m in matches if all(m.get(k) == v for k, v in given.items())]


def question_for(matches: list[dict]) -> str:
    fields = discriminating_fields(matches)
    if not fields:
        return "Please give me an email address or phone number that is on the account."
    return f"Which {fields[0]} is yours?"


def question_disclosing(matches: list[dict]) -> str:
    """The anti-pattern: reading the candidates back to someone who may be none of them."""
    options = " or ".join(f"the one in {m['building']}, unit {m['unit']}" for m in matches)
    return f"Is it {options}?"


def question_over_asking(matches: list[dict]) -> str:
    """The anti-pattern: asking for every field when one is enough."""
    fields = discriminating_fields(matches)
    return f"Please give me your {', '.join(fields[:-1])} and {fields[-1]}."
