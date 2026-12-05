"""Example 1 — Grep for content, Glob for paths, and which of them a session really has.

Run: python3 -m ccar_f.ts_2_5.ex1_select_search_tool
"""
from __future__ import annotations

import sys

from . import selector
from .fixtures import REPO
from .repo import Repo

JOBS = [
    ("find every caller of charge_customer", {"asks_about": "contents"}),
    ("locate where the message 'card declined' is raised", {"asks_about": "contents"}),
    ("list every *.test.tsx file", {"asks_about": "names"}),
    ("open billing/charge.py to see the function", {"asks_about": "one-file"}),
    ("change TIMEOUT in config/settings.py (it occurs once)", {"asks_about": "change", "anchor_unique": True}),
    ("change timeout in a file where it occurs three times", {"asks_about": "change", "anchor_unique": False}),
    ("create docs/changelog.md", {"asks_about": "create"}),
    ("run the test suite", {"asks_about": "command"}),
]


def main(argv: list[str]) -> None:
    print("== which tool for which job")
    for job, goal in JOBS:
        pick = selector.select_tool(selector.classify(goal))
        print(f"  {job:55} -> {pick['tool']}")
    repo = Repo(dict(REPO))
    print("== Grep: what the files contain")
    for path, n, line in repo.grep(r"card declined"):
        print(f"  {path}:{n}: {line.strip()}")
    print(f"  files that mention charge_customer: {sorted({p for p, _, _ in repo.grep(r'charge_customer')})}")
    print("== Glob: what the files are called")
    print(f"  **/*.test.tsx   -> {repo.glob('**/*.test.tsx')}")
    print(f"  billing/*.py    -> {repo.glob('billing/*.py')}")
    print(f"  **/*charge*     -> {repo.glob('**/*charge*')}")
    print("== the mistake of asking Glob a content question")
    print(f"  Glob **/*card_declined* -> {repo.glob('**/*card_declined*')}   (the message is inside billing/charge.py, whose NAME has no such text)")
    print("== is Grep/Glob a dedicated tool in the session?")
    cases = [
        ("linux, defaults", dict(platform="linux")),
        ("macos, --tools lists Grep", dict(platform="macos", tools_option={"Grep"})),
        ("linux, --allowedTools names Glob", dict(platform="linux", allowed_tools_option={"Glob"})),
        ("wsl, Bash removed", dict(platform="wsl", bash_removed=True)),
        ("linux, subagent lists Grep without Bash", dict(platform="linux", subagent_lists_without_bash={"Grep"})),
        ("windows, defaults", dict(platform="windows")),
    ]
    for label, kw in cases:
        print(f"  {label:42} dedicated={sorted(selector.dedicated_search_tools(**kw))} grep via: {selector.how_a_search_runs(tool='Grep', **kw)}")


if __name__ == "__main__":
    main(sys.argv[1:])
