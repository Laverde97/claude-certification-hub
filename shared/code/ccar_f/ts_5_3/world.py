"""Invented feeds with scripted behaviour for a freight forwarder's weekly port briefing. No network.

A feed answers one query per call. Its script lists what the next calls do; the last entry repeats.
  ("ok", [items])            records found
  ("empty",)                 the query worked and nothing matches (a valid empty result)
  ("timeout",)               no reply in time (may pass on a later call)
  ("denied",)                the credential cannot read this feed (will not pass on a retry)
  ("cutoff", [items], total) the feed closed after some of the records
"""
from __future__ import annotations


class FeedError(Exception):
    def __init__(self, kind: str, detail: str, partial: tuple = (), total: int | None = None) -> None:
        super().__init__(detail)
        self.kind, self.detail, self.partial, self.total = kind, detail, tuple(partial), total


class Feed:
    def __init__(self, name: str, script: list, alternatives: tuple = ()) -> None:
        self.name, self.script, self.alternatives, self.calls = name, list(script), tuple(alternatives), 0

    def query(self, q: str) -> list:
        step = self.script[min(self.calls, len(self.script) - 1)]
        self.calls += 1
        kind = step[0]
        if kind == "ok":
            return list(step[1])
        if kind == "empty":
            return []
        if kind == "timeout":
            raise FeedError("timeout", "no reply within 8 s")
        if kind == "denied":
            raise FeedError("denied", "credential has no read scope for this feed")
        if kind == "cutoff":
            raise FeedError("cutoff", f"feed closed after {len(step[1])} of {step[2]} records", step[1], step[2])
        raise ValueError(kind)


def make_world(customs_denied: bool = False, rail_down: bool = False) -> dict[str, Feed]:
    """The default week: one feed recovers on a retry, one is empty, one is cut off, one is refused."""
    return {
        "berths": Feed("berths", [("ok", ["Berth 4 free from Tuesday", "Berth 7 closed for dredging"])]),
        "customs": Feed("customs", [("denied",)] if customs_denied else [("empty",)]),
        "vessels": Feed("vessels", [("cutoff", ["MV Alder due Monday", "MV Brisa due Monday", "MV Corvo due Wednesday"], 5)]),
        "rail": Feed("rail", [("timeout",)] if rail_down else [("timeout",), ("ok", ["Slot R12 confirmed Thursday", "Slot R14 waitlisted"])]),
        "tariffs": Feed("tariffs", [("denied",)], ("tariffs_archive",)),
        "weather": Feed("weather", [("denied",)]),
        "tariffs_archive": Feed("tariffs_archive", [("ok", ["Schedule dated March, may be out of date"])]),
    }


TOPICS = [("Berths", "berths"), ("Customs holds", "customs"), ("Vessel arrivals", "vessels"),
          ("Rail slots", "rail"), ("Tariffs", "tariffs"), ("Weather windows", "weather")]
