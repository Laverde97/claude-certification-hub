"""Made-up data for the TS 3.5 examples: names, a test suite's rows, caching considerations and issues. Nothing here is real data."""
from __future__ import annotations

from .spec import Reading

# ---- Example 1 --------------------------------------------------------------------------------------------------------------
TARGET = Reading("drop", "particles", "title")              # the reading the author has in mind and never wrote down
EXAMPLES = [("Ana Pérez", "Pérez, Ana"),                     # plain: all twelve readings agree on it
            ("Dr. Juan de la Cruz", "de la Cruz, Juan"),     # a title and a particle: decides title and surname
            ("maría ortiz", "Ortiz, María"),                 # lower case input: decides case
            ("Luis Alberto Gómez", "Gómez, Luis Alberto")]   # two given names: separates last from last-two
EASY = [("Ana Pérez", "Pérez, Ana"), ("Carlos Ruiz", "Ruiz, Carlos"), ("Sara Gil", "Gil, Sara"), ("Pablo Neruda", "Neruda, Pablo")]
QUIRK = ("Ms. Elena del Valle", "Del Valle, Elena")                # a one-off exception copied from a legacy record
HELD_OUT = ["Ms. Rosa del Río", "Carlos Ruiz Zafón", "jorge luis von stein", "Pablo Neruda", "Dra. Marta Gil"]

# ---- Example 2: a migration script ------------------------------------------------------------------------------------------
PERF_ROWS = 600
PERF_UNIQUE = 550
PERF_BUDGET = 6_000                                           # comparisons allowed for deduplicating the full export

# ---- Example 4: issues and the settings they touch --------------------------------------------------------------------------
DOMAINS = {"retries": (0, 1, 3), "idempotency": ("off", "on"), "log_level": ("debug", "info"), "date_format": ("us", "iso"), "timezone": ("local", "utc")}
INITIAL = {"retries": 1, "idempotency": "off", "log_level": "debug", "date_format": "us", "timezone": "local"}
