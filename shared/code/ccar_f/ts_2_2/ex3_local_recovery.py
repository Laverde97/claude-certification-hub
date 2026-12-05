"""Example 3 — a subagent retries transient failures locally and propagates only what it cannot resolve.

Run: python3 -m ccar_f.ts_2_2.ex3_local_recovery
"""
from __future__ import annotations

import json
import sys

from .mock_server import MockServer
from .recovery import abort_on_first_error, run_batch, swallow_failures

BATCH = ["ORD-1001", "ORD-1002", "ORD-1009", "ORD-2001", "my last order"]


def main(argv: list[str]) -> None:
    print("batch:", BATCH)
    server = MockServer()
    report = run_batch(server, "lookup_order", "order_id", BATCH)
    print(f"\nlocal recovery: status={report['status']} coverage={report['coverage']} calls={server.calls}")
    for item in report["completed"]:
        print(f"  completed {item['input']} after {item['attempts']} attempt(s)")
    print("  what the coordinator receives for the rest:")
    print(json.dumps(report["unresolved"], indent=2, sort_keys=True))
    for name, fn in (("abort on first error", abort_on_first_error), ("swallow failures", swallow_failures)):
        other = fn(MockServer(), "lookup_order", "order_id", BATCH)
        print(f"\n{name}: status={other['status']} coverage={other['coverage']} unresolved={len(other['unresolved'])}")


if __name__ == "__main__":
    main(sys.argv[1:])
