"""Interview generator for an unfamiliar domain (a caching layer), and the design that each answer changes.

TEACHING MODEL. The considerations, their options, the cost of finding each one late and the chance that a team has not
considered it are teaching choices written for this unit: they are general engineering knowledge, not statements about any
product. The generator is a template, not a language model. It shows what a good interview surfaces and when it is worth it.
"""
from __future__ import annotations

from dataclasses import dataclass

REQUEST = "Cache product prices in front of the pricing service."
STATED = {"memory"}                       # what the developer already decided and wrote in the request
QUESTION_COST = 1.5                       # teaching choice: minutes of reading and answering, in abstract units
SETUP_COST = 2.0


@dataclass(frozen=True)
class Consideration:
    topic: str
    question: str
    options: tuple[tuple[str, str, str], ...]     # (option id, answer, design decision it leads to)
    late_cost: int                                 # teaching choice: cost of discovering the point after implementing


CONSIDERATIONS = [
    Consideration("invalidation", "How soon must a price change be visible to shoppers?",
                  (("a", "Within a few seconds", "invalidate on every price-change event, with a 60 s expiry as a safety net"),
                   ("b", "Within a few minutes", "expire entries after 300 s and do nothing else"),
                   ("c", "By the next day", "refresh the whole cache once a night")), 8),
    Consideration("failure-mode", "What should shoppers see when the pricing service is down and an entry has expired?",
                  (("a", "The last known price, for a limited time", "serve an expired entry for up to 10 minutes when the service fails"),
                   ("b", "An error, because a wrong price is worse", "fail closed: return an error when the service fails")), 9),
    Consideration("stampede", "What happens when one very popular entry expires: how many requests ask for it, and how costly is one recompute?",
                  (("a", "Few requests and a cheap recompute", "no protection"),
                   ("b", "Thousands of requests and a costly recompute", "let one request recompute while the others wait (single flight), and add jitter to expiry times")), 6),
    Consideration("sharing", "How many application instances will read the cache?",
                  (("a", "One process", "keep the cache in process memory"),
                   ("b", "Several instances behind a balancer", "use a shared cache, so that every instance sees the same invalidation")), 7),
    Consideration("key", "Does the price depend on who asks (customer tier, region, currency)?",
                  (("a", "No, one price per product", "key by product id"),
                   ("b", "Yes, by customer tier", "key by product id and tier, so one tier never sees another tier's price")), 8),
    Consideration("visibility", "How will anyone know that the cache is helping or serving stale values?",
                  (("a", "Nobody will look", "no metrics"),
                   ("b", "The team watches hit rate and age", "export hit rate and the age of served entries")), 3),
    Consideration("memory", "How many distinct entries, and how large?",
                  (("a", "Small enough to fit without limits", "no size limit"),
                   ("b", "Large", "bound the size and evict the least recently used")), 4),
]

BASELINE = {"invalidation": "expire entries after 300 s and do nothing else", "failure-mode": "fail closed: return an error when the service fails",
            "stampede": "no protection", "sharing": "keep the cache in process memory", "key": "key by product id", "visibility": "no metrics",
            "memory": "no size limit"}

# One answer per question: what the developer says when asked (made up).
ANSWERS = {"invalidation": "a", "failure-mode": "a", "stampede": "b", "sharing": "b", "key": "b", "visibility": "b"}


def interview(known: set[str], p_unaware: float) -> list[tuple[Consideration, float]]:
    """Questions on topics not already stated, with the expected saving of asking each; keep those that pay for themselves."""
    rows = [(c, round(p_unaware * c.late_cost, 2)) for c in CONSIDERATIONS if c.topic not in known]
    return sorted([r for r in rows if r[1] > QUESTION_COST], key=lambda r: (-r[1], r[0].topic))


def design_after(answers: dict[str, str]) -> dict[str, str]:
    design = dict(BASELINE)
    for c in CONSIDERATIONS:
        if c.topic in answers:
            design[c.topic] = next(d for oid, _, d in c.options if oid == answers[c.topic])
    return design


def changed(answers: dict[str, str]) -> list[str]:
    after = design_after(answers)
    return [t for t in BASELINE if after[t] != BASELINE[t]]


def worth_it(known: set[str], p_unaware: float) -> tuple[float, float]:
    """(expected saving, cost) of interviewing, with the questions that pay for themselves."""
    qs = interview(known, p_unaware)
    return round(sum(s for _, s in qs), 2), round(SETUP_COST + QUESTION_COST * len(qs), 2) if qs else 0.0


def spec(answers: dict[str, str]) -> list[str]:
    """The text that would be written to SPEC.md and carried into a fresh session."""
    after = design_after(answers)
    return [f"- {c.topic}: {after[c.topic]}" for c in CONSIDERATIONS if c.topic in answers]
