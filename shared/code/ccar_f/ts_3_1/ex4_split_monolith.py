"""Example 4 — split a monolithic CLAUDE.md into topic files, then check size, content and secrets.

Run: python3 -m ccar_f.ts_3_1.ex4_split_monolith
"""
from __future__ import annotations

import sys

from .fixtures import MONOLITH
from .splitter import LIMIT, check_split, lint_secrets, split_monolith
from .memory import Memory


def main(argv: list[str]) -> None:
    lines = len(MONOLITH.splitlines())
    print(f"== the monolith: {lines} lines (target: under {LIMIT}; over the target: {lines >= LIMIT})")
    print(f"  secret-like assignments: {lint_secrets({'CLAUDE.md': MONOLITH})}")
    # the secret section is removed by hand before splitting: the fix is to delete the value, not to move it
    clean = MONOLITH.split("## Credentials")[0].rstrip("\n") + "\n"
    result = split_monolith(clean, keep=("Project overview", "Commands"), personal=("My editor setup",))
    check = check_split(clean, result)
    print("== after the split")
    for path, n in check["sizes"].items():
        print(f"  {path:36} {n:4} lines")
    print(f"  personal part (move to the user file or CLAUDE.local.md): {len(result['personal'].splitlines())} lines")
    print(f"  files at or over {LIMIT} lines: {check['over_limit']}")
    print(f"  original content lines lost: {len(check['lost'])}; lines added by the split: {check['added']}")
    print("== launch sees the same instructions as before")
    mem = Memory(dict(result["files"]))
    print(f"  loaded at launch: {mem.order()}")
    before = {l for l in clean.splitlines() if l.startswith('- ')} - {l for l in result["personal"].splitlines()}
    after = {l for item in mem.loaded for l in item.text.splitlines()}
    print(f"  every non-personal bullet still loaded: {before <= after}")
    print("== a topic file that is still too long is a smell of its own")
    long_text = "# T\n\n## Everything\n" + "- rule\n" * 210
    print(f"  {check_split(long_text, split_monolith(long_text))['over_limit']}")


if __name__ == "__main__":
    main(sys.argv[1:])
