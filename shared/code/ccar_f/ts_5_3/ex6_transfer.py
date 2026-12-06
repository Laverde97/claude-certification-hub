"""Example 6: the same design in another setting, a nightly currency-rate ingest with one feed per currency."""
from __future__ import annotations

import sys

from .coordinator import coverage_summary, render, run_degrading
from .world import Feed

FEEDS = {
    "eur_rates": Feed("eur_rates", [("ok", ["EUR/USD 1.0840"])]),
    "gbp_rates": Feed("gbp_rates", [("timeout",), ("ok", ["GBP/USD 1.2710"])]),
    "jpy_rates": Feed("jpy_rates", [("denied",)], ("jpy_rates_prev",)),
    "jpy_rates_prev": Feed("jpy_rates_prev", [("ok", ["JPY/USD 0.00660 (previous close)"])]),
    "chf_rates": Feed("chf_rates", [("empty",)]),
    "aud_rates": Feed("aud_rates", [("cutoff", ["AUD/USD 0.6620"], 3)]),
}
TOPICS = [("Euro", "eur_rates"), ("Pound", "gbp_rates"), ("Yen", "jpy_rates"), ("Franc", "chf_rates"), ("Australian dollar", "aud_rates")]


def main(argv: list[str] | None = None) -> None:
    lines, actions = run_degrading(FEEDS, TOPICS, "close of day")
    for topic, action in actions:
        print(f"{topic:<18}-> {action.kind}")
    print()
    print(render(lines))
    print(coverage_summary(lines))


if __name__ == "__main__":
    main(sys.argv[1:])
