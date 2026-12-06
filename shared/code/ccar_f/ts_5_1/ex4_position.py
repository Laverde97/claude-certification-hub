"""Example 4: where a finding sits in a long input, under an invented start-and-end reader."""
from __future__ import annotations

import sys

from .aggregate import REPORTS, concatenate, skim, structured

CRITICAL = "stops before the strike"


def main(argv: list[str] | None = None) -> None:
    plain, framed = concatenate(REPORTS), structured(REPORTS)
    for name, text in (("plain concatenation", plain), ("summary first + section headers", framed)):
        seen = skim(text)
        print(f"{name}: {len(text)} characters; critical finding visible to the start-and-end reader: "
              f"{CRITICAL in seen}")
    print("\nFirst lines of the structured input:")
    print("\n".join(framed.splitlines()[:5]))
    middle = plain.find(CRITICAL)
    print(f"\nIn the plain input the critical finding starts at character {middle} of {len(plain)}")


if __name__ == "__main__":
    main(sys.argv[1:])
