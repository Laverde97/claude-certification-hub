"""Example 1: a summary that loses its sources, a summary that keeps them, and what a reviewer can ask of each."""
from __future__ import annotations

import sys

from .engine import answer_challenge, blocking, cite, compress, merge, recompress
from .world import ebike_outputs

TOPICS = ("commuter_share", "retail_price_median", "battery_fire_incidents")


def main(argv: list[str] | None = None) -> None:
    claims = merge(ebike_outputs())
    subset = [c for c in claims if c.topic in TOPICS and not blocking(c)]
    print(f"== A. {len(subset)} usable claims on three topics, each with a document, a URL, an excerpt and dates")

    print("\n== B. anti-pattern: summarise without claim-source mappings, then summarise the summaries")
    layer1 = compress(subset, keep_mappings=False)
    layer2 = recompress(layer1)
    for s in layer1:
        print(f"  layer 1: {s.text}")
    for s in layer2:
        print(f"  layer 2: {s.text}")
    print(f"  statements with a source: layer 1 {sum(bool(s.support) for s in layer1)} of {len(layer1)}, layer 2 {sum(bool(s.support) for s in layer2)} of {len(layer2)}")
    print(f"  a reviewer asks where the commuter-share range comes from: {len(answer_challenge(layer2, 'commuter_share'))} claims to point at")

    print("\n== C. correction: keep the mapping with every statement, and merge mappings when statements are merged")
    layer1 = compress(subset, keep_mappings=True)
    layer2 = recompress(layer1)
    for s in layer2:
        print(f"  layer 2: {s.text}")
        for c in s.support:
            print(f"      from {c.cid}: {cite(c)}")
    print(f"  statements with a source: layer 2 {sum(bool(s.support) for s in layer2)} of {len(layer2)}")
    ask = answer_challenge(layer2, "commuter_share")
    print(f"  the same question now has {len(ask)} claims behind the range, for example: \"{ask[0].excerpt}\"")
    print("  still missing: the range hides that the 12.0 % and 15.0 % figures describe different years (Examples 3 and 4)")


if __name__ == "__main__":
    main(sys.argv[1:])
