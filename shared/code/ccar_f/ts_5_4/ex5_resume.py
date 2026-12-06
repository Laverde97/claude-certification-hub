"""Example 5: crash recovery with per-agent state and a manifest, and what goes wrong without care."""
from __future__ import annotations

import json
import sys

from .engine import Crash, Workspace, coordinator_run
from .world import ferry_world


def crashed(world, **kw) -> Workspace:
    ws = Workspace()
    try:
        coordinator_run(world, ws, resume=False, **kw)
    except Crash as err:
        print(f"   crash: {err}")
    return ws


def main(argv: list[str] | None = None) -> None:
    world = ferry_world()
    print("A. Crash after the third agent's work, nothing saved: start over")
    first = coordinator_run(world, Workspace(), resume=False)
    print(f"   an uninterrupted run reads {first['words']} words")
    restart = coordinator_run(world, Workspace(), resume=True)
    print(f"   a restart with no saved state reruns {restart['reran']} and reads {restart['words']} words, whatever was finished before the crash\n")

    print("B. The same crash, with state files and a manifest")
    ws = crashed(world, crash_after="ops")
    print(f"   saved before the crash: {sorted(ws.files)}")
    out = coordinator_run(world, ws, resume=True)
    print(f"   resume reused {out['reused']}; reran {out['reran']}; read {out['words']} words; status {out['status']}\n")

    print("C. Anti-pattern: trusting the manifest after the code changed")
    renamed = ferry_world()
    renamed.files["bookings/holds.py"] = renamed.files["bookings/holds.py"].replace("SeatHoldReaper", "HoldExpiryJob")
    renamed.version = "r42"
    ws = crashed(world, crash_after="ops")
    blind = coordinator_run(renamed, ws, resume=True)
    print(f"   blind resume: bookings -> {blind['results']['bookings']} (reused {blind['reused']})")
    ws = crashed(world, crash_after="ops")
    checked = coordinator_run(renamed, ws, resume=True, validate=True)
    print(f"   resume that compares the saved hash with the file: bookings -> {checked['results']['bookings']} (reran {checked['reran']})\n")

    print("D. Anti-pattern: writing the manifest in place")
    ws = crashed(world, tear_manifest_after="fares", atomic=False)
    print(f"   manifest.json now holds: {ws.files['manifest.json']!r}")
    torn = coordinator_run(world, ws, resume=True, atomic=False)
    print(f"   resume: {torn['status']} ({torn['note']}); {len([p for p in ws.files if p.startswith('state/')])} state files exist, but no readable manifest lists them")
    ws = crashed(world, tear_manifest_after="fares", atomic=True)
    print(f"   write to a temporary file, then rename: manifest.json still holds {sorted(__import__('json').loads(ws.files['manifest.json'])['agents'])}; leftover {[p for p in ws.files if p.endswith('.tmp')]}")
    safe = coordinator_run(world, ws, resume=True)
    print(f"   resume reused {safe['reused']} and reran {safe['reran']}")


    print("\nE. Anti-pattern: recording the agent as done before its state is saved")
    for first in (True, False):
        ws = crashed(world, manifest_first=first, tear_state_of="fares")
        entries = sorted(json.loads(ws.files["manifest.json"])["agents"]) if "manifest.json" in ws.files else []
        print(f"   {'manifest first' if first else 'state first   '}: manifest lists {entries}; state/fares.json holds {len(ws.files.get('state/fares.json', ''))} characters")
        out = coordinator_run(world, ws, resume=True, trust_manifest=True)
        print(f"      resume that believes the manifest: lost {out['lost']}, reran {out['reran']}")

if __name__ == "__main__":
    main(sys.argv[1:])
