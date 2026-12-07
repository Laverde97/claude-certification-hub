"""Example 5: the whole run, from four subagents to a report, done naively and done with mappings and dates."""
from __future__ import annotations

import sys

from .engine import (blocking, classify, compress, decide, disagreeing_pairs, fmt, merge, merge_last_wins, recompress,
                     findings_naming_sources, render_report, resolve_arbitrary)
from .world import TOPIC_LABEL, ebike_outputs


def main(argv: list[str] | None = None) -> None:
    outputs = ebike_outputs()
    raw = [c for a in sorted(outputs) for c in outputs[a]]

    print("== A. naive: last write wins, bare sentences, an average for anything that disagrees")
    flat = merge_last_wins(outputs)
    naive_lines = [s.text for s in recompress(compress(flat, keep_mappings=False))]
    for line in naive_lines:
        print("  " + line)
    print(f"  lines that name a source: 0 of {len(naive_lines)}")

    print("\n== B. structured: validate, merge mappings, classify by document and period, annotate, let the coordinator decide")
    merged = merge(outputs)
    usable = [c for c in merged if not blocking(c)]
    returned = sorted({c.topic for c in merged if blocking(c)})
    findings = classify(usable)
    conflict = next(f for f in findings if f.status == "conflict")
    decision = decide(conflict, "c01", "the question asks for the main mode of the commuting trip, which is how the survey counts")
    report = render_report(findings, decisions={(conflict.topic, conflict.period): decision})
    for line in report:
        print("  " + line)
    gap = [t for t in returned if t not in {c.topic for c in usable}]
    for t in gap:
        print(f"  no usable source for '{TOPIC_LABEL[t]}': {sum(c.topic == t for c in merged)} claims were sent back (no excerpt, or the excerpt does not contain the value)")

    ok, total = findings_naming_sources(report, findings)
    print("\n== C. what changed")
    print(f"  findings whose documents are all named in the report: naive 0 of {len(naive_lines)} lines, structured {ok} of {total}")
    blind, aware = disagreeing_pairs(usable, False), disagreeing_pairs(usable, True)
    print(f"  contradictions: a date-blind comparison finds {len(blind)}; one real disagreement is annotated; {len(blind) - len(aware)} were time differences")
    print(f"  average that the naive route would print for the contested figure: {resolve_arbitrary(conflict, 'average'):.2f} %, which no document says")


if __name__ == "__main__":
    main(sys.argv[1:])
