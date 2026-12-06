"""Verbose lookup results and trimming. The record layout and every value are invented."""
from __future__ import annotations

import json

FIELDS = ["id", "status", "booked_on", "room", "rate", "currency", "cancel_until", "check_in",
          "wing", "floor", "key_box", "cleaner", "capacity", "area_m2", "layout", "catering",
          "supplier", "contract", "margin", "promo", "loyalty_points", "gift", "notes", "audit_a",
          "audit_b", "audit_c", "audit_d", "audit_e", "audit_f", "audit_g", "audit_h"]


def lookup(n: int) -> dict:
    """A deterministic 31-field record; the text is padded the way real systems pad."""
    rec = {k: f"{k}-value-{n}-" + "x" * 14 for k in FIELDS}
    rec.update(id=f"BK-{n:04d}", status="confirmed", rate="84.00", currency="EUR",
               cancel_until="2026-05-30", check_in="14:00")
    return rec


def size(obj) -> int:
    """Characters of JSON, a crude stand-in for tokens (about four characters per token)."""
    return len(json.dumps(obj, separators=(",", ":")))


def trim(record: dict, keep: list[str]) -> dict:
    return {k: record[k] for k in keep if k in record}


def clear_old(results: list[dict], keep_recent: int) -> list:
    """Toy version of clearing: older results become a marker saying they were removed."""
    cut = max(len(results) - keep_recent, 0)
    return [{"cleared": r["id"]} for r in results[:cut]] + results[cut:]
