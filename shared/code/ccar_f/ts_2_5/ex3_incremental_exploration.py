"""Example 3 — build understanding step by step instead of reading everything first.

Run: python3 -m ccar_f.ts_2_5.ex3_incremental_exploration
"""
from __future__ import annotations

import sys

from . import explorer
from .fixtures import REPO
from .repo import Repo


def main(argv: list[str]) -> None:
    total_files = sum(1 for p in REPO if p.endswith(explorer.CODE))
    print(f"== the repository: {len(REPO)} files, {total_files} of them code, {sum(len(t) for t in REPO.values())} characters")
    inc = Repo(dict(REPO))
    result = explorer.trace_callers(inc, "charge_customer")
    print("== incremental: Grep an entry point, Read only what a hit points to")
    for entry in inc.log:
        print(f"  {entry}")
    print(f"  callers found      : {result['callers']}")
    print(f"  names searched     : {result['names_searched']}")
    print(f"  files read         : {len(result['files_read'])} of {total_files} -> {result['files_read']}")
    print(f"  tool calls, chars  : {result['tool_calls']}, {result['chars_read']}")
    base = Repo(dict(REPO))
    everything = explorer.read_everything(base, "charge_customer")
    print("== baseline: read every code file first")
    print(f"  files read         : {len(everything['files_read'])} of {total_files}")
    print(f"  tool calls, chars  : {everything['tool_calls']}, {everything['chars_read']}")
    print(f"  same callers       : {everything['callers'] == result['callers']}")
    print(f"  chars saved        : {everything['chars_read'] - result['chars_read']} ({100 * (everything['chars_read'] - result['chars_read']) // everything['chars_read']} %)")
    print("== the cost is not always lower: a repository of three files")
    tiny = {k: REPO[k] for k in ("billing/charge.py", "billing/__init__.py", "tests/test_charge.py")}
    a = explorer.trace_callers(Repo(dict(tiny)), "charge_customer")
    b = explorer.read_everything(Repo(dict(tiny)), "charge_customer")
    print(f"  incremental: {a['tool_calls']} calls, {a['chars_read']} chars   everything: {b['tool_calls']} calls, {b['chars_read']} chars")


if __name__ == "__main__":
    main(sys.argv[1:])
