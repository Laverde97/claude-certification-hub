"""Example 2 — Edit needs a unique anchor; when it cannot have one, Read the whole file and Write it back.

Run: python3 -m ccar_f.ts_2_5.ex2_edit_and_fallback
"""
from __future__ import annotations

import difflib
import sys

from .fixtures import SETTINGS_WITH_REPEATS
from .repo import Repo

PATH = "config/service.ini"


def changed_lines(before: str, after: str) -> list[str]:
    return [d for d in difflib.unified_diff(before.splitlines(), after.splitlines(), lineterm="", n=0) if d[:1] in "+-" and d[:3] not in ("+++", "---")]


def main(argv: list[str]) -> None:
    print("== 1. a unique anchor: Edit works")
    repo = Repo({PATH: SETTINGS_WITH_REPEATS}, read_rule="always")
    print(f"  Edit before any Read (strict model): {repo.edit(PATH, '[cache]', '[cache2]')}")
    repo.read(PATH)
    print(f"  Edit '[cache]' after a full Read       : {repo.edit(PATH, '[cache]', '[cache2]')}")
    print("== 2. the anchor repeats: Edit refuses")
    repo = Repo({PATH: SETTINGS_WITH_REPEATS})
    repo.read(PATH)
    print(f"  Edit 'timeout = 30' -> 'timeout = 60'  : {repo.edit(PATH, 'timeout = 30', 'timeout = 60')}")
    print("== 3. three ways out, same goal: change only the replica's timeout")
    longer = Repo({PATH: SETTINGS_WITH_REPEATS}); longer.read(PATH)
    r = longer.edit(PATH, "[replica]\ntimeout = 30", "[replica]\ntimeout = 60")
    print(f"  longer unique anchor : {r} -> {changed_lines(SETTINGS_WITH_REPEATS, longer.files[PATH])}")
    every = Repo({PATH: SETTINGS_WITH_REPEATS}); every.read(PATH)
    r = every.edit(PATH, "timeout = 30", "timeout = 60", replace_all=True)
    print(f"  replace_all          : {r} -> {len(changed_lines(SETTINGS_WITH_REPEATS, every.files[PATH]))} changed lines (all three sections changed)")
    fb = Repo({PATH: SETTINGS_WITH_REPEATS})
    text = fb.read(PATH)
    sections = text.split("\n\n")
    sections[1] = sections[1].replace("timeout = 30", "timeout = 60")
    r = fb.write(PATH, "\n\n".join(sections))
    print(f"  Read + Write         : {r} -> {changed_lines(SETTINGS_WITH_REPEATS, fb.files[PATH])}")
    print(f"  tool calls so far    : {fb.log}")
    print("== 4. the fallback's hazard: Write after a PARTIAL read")
    bad = Repo({PATH: SETTINGS_WITH_REPEATS}, read_rule="never")
    head = bad.read(PATH, 1, 4)
    bad.write(PATH, head.replace("timeout = 30", "timeout = 60"))
    lost = len(SETTINGS_WITH_REPEATS.splitlines()) - len(bad.files[PATH].splitlines())
    print(f"  file had {len(SETTINGS_WITH_REPEATS.splitlines())} lines, now {len(bad.files[PATH].splitlines())}: {lost} lines silently gone")
    print("== 5. the strict model refuses a Write on an unread file")
    strict = Repo({PATH: SETTINGS_WITH_REPEATS}, read_rule="always")
    strict.read(PATH, 1, 4)
    print(f"  Write after a partial read: {strict.write(PATH, 'x')}")
    created = strict.write("config/new.ini", "[new]")
    print(f"  Write to a NEW file       : {created}")


if __name__ == "__main__":
    main(sys.argv[1:])
