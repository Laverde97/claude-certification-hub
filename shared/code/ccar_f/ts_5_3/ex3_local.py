"""Example 3: transient failures recovered inside the subagent, and what is propagated when recovery fails."""
from __future__ import annotations

import sys

from .coordinator import decide
from .report import MAX_LOCAL_ATTEMPTS, investigate, process_batch, repeat_refused, retry_without_cap, structured
from .world import Feed, make_world


def main(argv: list[str] | None = None) -> None:
    print("A. A timeout that passes on the second call (rail)")
    for local in (True, False):
        feeds = make_world()
        report = investigate(feeds["rail"], "this week", local_recovery=local)
        msg = structured(report)
        print(f"   subagent recovers locally: {local!s:<5} -> message status {msg['status']:<5} attempts {msg['attempts']} -> coordinator: {decide(msg).kind}")
    print("   without local recovery the coordinator carries a decision for every blip\n")

    print("B. A timeout that never passes (rail_down)")
    feeds = make_world(rail_down=True)
    report = investigate(feeds["rail"], "this week")
    msg = structured(report)
    print(f"   calls made by the subagent: {feeds['rail'].calls} (cap {MAX_LOCAL_ATTEMPTS})")
    for key in ("status", "failure_type", "attempted", "attempts", "retryable", "partial_results", "alternatives"):
        print(f"   {key:<16}: {msg[key]}")

    print("\nC. A refusal is not retried locally")
    feeds = make_world()
    report = investigate(feeds["tariffs"], "this week")
    print(f"   calls made: {feeds['tariffs'].calls}; failure_type {report.failure_type}; retryable {report.retryable}; alternatives {report.alternatives}")

    print("\nD. The anti-pattern behind C: repeating a refusal")
    feeds = make_world()
    result = repeat_refused(feeds["tariffs"], "this week")
    print(f"   calls made: {result['calls']}; answers: {result['answers']}; failure_type {result['failure_type']}")
    print("   the answer never changed; part C reached the same report with 1 call")

    print("\nE. The anti-pattern behind B: retrying with no cap (a safety stop of 50 calls ends the demonstration)")
    dead = Feed("rail_down", [("timeout",)])
    uncapped = retry_without_cap(dead, "this week")
    print(f"   calls made: {uncapped['calls']}; stopped by: {uncapped['stopped_by']}; compare part B: {MAX_LOCAL_ATTEMPTS} calls, then a report")

    print("\nF. Skipped records reported as complete")
    records = [{"id": "r1"}, {"id": "r2", "bad": True}, {"id": "r3"}, {"id": "r4", "bad": True}, {"id": "r5"}]
    print(f"   silent skip   : {process_batch(records, report_skips=False)}")
    print(f"   skips reported: {process_batch(records, report_skips=True)}")
    print("   the first message looks like a perfect run of 3 records; the second says 3 of 5 and names the two missing")


if __name__ == "__main__":
    main(sys.argv[1:])
