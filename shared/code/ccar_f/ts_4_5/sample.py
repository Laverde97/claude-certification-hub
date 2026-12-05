"""Cost of refining a prompt on a sample first. Pass rates and prices are invented."""
from __future__ import annotations

# document kind -> (share of 100 documents, passes with prompt v1, passes with prompt v2)
KINDS = {"typed form": (70, True, True), "two currencies": (20, False, True), "scanned table": (10, False, False)}
TOTAL = 4_000
SYNC_UNITS = 1.0           # assumed price of one request on the synchronous API
BATCH_UNITS = 0.5          # half of it in a batch


def population() -> list[str]:
    """Documents in arrival order: the common kind first, the rare kinds at the end."""
    return [kind for kind, (share, *_) in KINDS.items() for _ in range(share * TOTAL // 100)]


def first_n(n: int) -> list[str]:
    return population()[:n]


def per_kind(n: int) -> list[str]:
    return [kind for kind in KINDS for _ in range(n)]


def failures(docs: list[str], version: int) -> list[str]:
    return [d for d in docs if not KINDS[d][version]]


def campaign(version: int, sample_size: int = 0, sample_rounds: int = 0) -> dict:
    """One full batch, then one corrective batch for what failed (assumed to work)."""
    failed = len(failures(population(), version))
    sample_cost = sample_size * sample_rounds * SYNC_UNITS
    return {"failed_first_pass": failed, "requests": TOTAL + failed,
            "cost": sample_cost + (TOTAL + failed) * BATCH_UNITS}
