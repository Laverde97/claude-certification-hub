"""Example 4 — callers behind re-exports, aliases and wrappers: list the exported names, then search each.

Run: python3 -m ccar_f.ts_2_5.ex4_wrapper_modules
"""
from __future__ import annotations

import sys

from . import explorer
from .fixtures import EXPECTED_CALLERS, REPO
from .repo import Repo


def main(argv: list[str]) -> None:
    print("== one Grep for the original name: the anti-pattern")
    naive = explorer.naive_callers(Repo(dict(REPO)), "charge_customer")
    print(f"  found {len(naive)} of {len(EXPECTED_CALLERS)}: {naive}")
    print(f"  missed: {sorted(set(EXPECTED_CALLERS) - set(naive))}")
    print("== step 1: which names does each module on the path export?")
    for path in ("billing/__init__.py", "payments/gateway.py", "checkout/flow.py"):
        print(f"  {path:22} {explorer.exported_names(REPO[path])}")
    print("== step 2: search each name (a work list that grows as wrappers appear)")
    repo = Repo(dict(REPO))
    result = explorer.trace_callers(repo, "charge_customer")
    for n, name in enumerate(result["names_searched"], 1):
        hits = sorted({p for p, _, _ in Repo(dict(REPO)).grep(rf"\b{name}\b")})
        print(f"  {n}. {name:18} appears in {hits}")
    print(f"  callers: {result['callers']}")
    print(f"  all expected callers found: {result['callers'] == EXPECTED_CALLERS}")
    print("== what a name search also returns that is not a caller")
    for path, n, line in Repo(dict(REPO)).grep(r"charge_customer"):
        if not path.endswith(".py") or path.startswith("legacy"):
            print(f"  {path}:{n}: {line.strip()[:70]}")


if __name__ == "__main__":
    main(sys.argv[1:])
