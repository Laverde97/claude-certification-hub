"""Example 2: checking claim-source records, merging them across subagents, and the merge that throws sources away."""
from __future__ import annotations

import sys

from .engine import blocking, cite, merge, merge_last_wins, problems
from .world import ebike_outputs


def main(argv: list[str] | None = None) -> None:
    outputs = ebike_outputs()
    raw = [c for agent in sorted(outputs) for c in outputs[agent]]
    print(f"== A. what the subagents returned: {len(raw)} claims from {len(outputs)} subagents")
    print(f"  {'claim':<6} {'returned by':<13} {'blocking':<44} {'dates'}")
    for c in sorted(raw, key=lambda c: (c.cid, c.found_by)):
        block = "; ".join(blocking(c)) or "-"
        dates = "; ".join(p for p in problems(c) if p not in blocking(c)) or "-"
        if block != "-" or dates != "-":
            print(f"  {c.cid:<6} {c.found_by[0]:<13} {block:<44} {dates}")
    print(f"  claims sent back to their subagent: {sum(bool(blocking(c)) for c in raw)}; kept and flagged for a missing date: {sum(bool(problems(c)) and not blocking(c) for c in raw)}")

    print("\n== B. merge: same document, topic, period and value become one claim; every finder is recorded")
    merged = merge(outputs)
    print(f"  {len(raw)} claims in, {len(merged)} out")
    for c in merged:
        if len(c.found_by) > 1:
            print(f"  {c.cid} {c.topic} {c.period}: found by {', '.join(c.found_by)}; one mapping kept: {cite(c)}")

    print("\n== C. anti-pattern: one entry per topic, the last one written")
    last = merge_last_wins(outputs)
    kept = {c.cid for c in last}
    lost = [c for c in merged if c.cid not in kept]
    print(f"  {len(merged)} claims in, {len(last)} out; {len(lost)} claims and their sources are gone")
    for c in last:
        if c.topic == "commuter_share":
            print(f"  commuter_share survives as {c.cid}: only the trade body's figure; the survey's two figures are not in the output")
    print(f"  documents named by the merged claims: {len({c.url for c in merged})}; by the last-wins output: {len({c.url for c in last})}")


if __name__ == "__main__":
    main(sys.argv[1:])
