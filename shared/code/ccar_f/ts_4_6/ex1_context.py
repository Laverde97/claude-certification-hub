"""Example 1: three ways of asking for a review, compared by what each request carries."""
from __future__ import annotations

import sys

from .model import handoff_with_rationale, independent_review, inspect, self_review


def main(argv: list[str] | None = None) -> None:
    for name, build in (("same conversation", self_review),
                        ("new one, with rationale", handoff_with_rationale),
                        ("independent", independent_review)):
        r = inspect(build())
        carried = ", ".join(k for k in ("author_reasoning", "requirement", "code") if r[k])
        print(f"{name:<24} messages={r['messages']}  carries: {carried}")


if __name__ == "__main__":
    main(sys.argv[1:])
