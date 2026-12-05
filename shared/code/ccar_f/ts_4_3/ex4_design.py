"""Example 4 — schema design: nullable fields, enum with other + detail, normalisation.

Run: python3 -m ccar_f.ts_4_3.ex4_design
"""
from __future__ import annotations

import sys

FIELDS = ("due_date", "tax", "po_number")
# 12 documents with three optional facts each; every other one is absent (18 of 36).
SOURCES = [{f: None if (i + j) % 2 == 0 else f"{f}-{i}" for j, f in enumerate(FIELDS)} for i in range(12)]
PLAUSIBLE = {"due_date": "2026-01-31", "tax": "0.00", "po_number": "PO-0001"}
CATEGORIES = ["invoice", "receipt", "invoice", "note", "invoice", "receipt", "invoice", "receipt", "invoice", "corrected-statement", "credit-note", "proforma"]
KNOWN = {"invoice", "receipt", "note"}
DATES = ["2026-03-04", "4 March 2026", "03/04/2026", "2026/03/11"] * 3


def to_iso(value: str) -> str | None:
    for fmt in ("%Y-%m-%d", "%d %B %Y", "%d/%m/%Y", "%Y/%m/%d"):
        try:
            return __import__("datetime").datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def extract_fields(source: dict, nullable: bool) -> dict:
    """An absent value becomes null when that is legal, and a plausible value when it is not."""
    return {f: v if v is not None or nullable else PLAUSIBLE[f] for f, v in source.items()}


def count_absent(nullable: bool) -> tuple[int, int]:
    """Return (fabricated, null) over the values that the sources do not contain."""
    got = [extract_fields(s, nullable)[f] for s in SOURCES for f in FIELDS if s[f] is None]
    return sum(v is not None for v in got), sum(v is None for v in got)


def classify(value: str, with_other: bool) -> tuple[str, str | None]:
    """Return (category, detail). Without 'other', an unknown value is forced into a known one."""
    if value in KNOWN:
        return value, None
    return ("other", value) if with_other else ("invoice", None)


def main(argv: list[str]) -> None:
    absent = sum(v is None for s in SOURCES for v in s.values())
    print(f"== {len(SOURCES)} documents with {absent} absent values")
    fabricated, null = count_absent(nullable=False)
    print(f"== required fields: the mock fills every absent value with a plausible one ({fabricated} fabricated, {null} null)")
    fabricated, null = count_absent(nullable=True)
    print(f"== optional nullable fields: the mock returns null ({fabricated} fabricated, {null} null)")
    outside = [c for c in CATEGORIES if c not in KNOWN]
    forced = sum(classify(c, False)[0] != c for c in outside)
    print(f"== enum without 'other': {forced} values outside the enum are forced into a wrong known value")
    results = [(c, classify(c, True)) for c in outside]
    kept = sum(cat == "other" and detail == c for c, (cat, detail) in results)
    print(f"== enum with 'other' + detail: {kept} values become 'other' with a detail string, {len(outside) - kept} wrong")
    iso = [to_iso(d) for d in DATES]
    print(f"== dates in four formats without a normalisation rule: {sum(1 for i, x in enumerate(iso) if x and x == DATES[i])} of {len(DATES)} already ISO")
    print(f"== with a normalisation rule: {sum(1 for x in iso if x)} of {len(DATES)} normalised to ISO")
    print("== the schema guarantees the shape; the prompt still has to say what a good value looks like")


if __name__ == "__main__":
    main(sys.argv[1:])
