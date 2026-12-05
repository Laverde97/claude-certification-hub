"""Example 1 — an interactive run hangs in CI, a `-p` run completes (denials and exit codes).

Run: python3 -m ccar_f.ts_3_6.ex1_runner
"""
from __future__ import annotations

import json
import sys

from .runner import JOB, RunConfig, run, json_output

CASES = [
    ("interactive `claude`, nobody at the terminal", RunConfig(print_mode=False)),
    ("interactive `claude`, a person at the terminal", RunConfig(print_mode=False, person_at_terminal=True)),
    ("`claude -p`, Manual mode, nothing approves", RunConfig(print_mode=True)),
    ("`claude -p`, Manual mode, the inline-comment tool is in --allowedTools", RunConfig(print_mode=True, allowed_tools=("mcp__inline_comment",))),
    ("`claude -p`, Manual mode, a hook approves Bash and the comment tool", RunConfig(print_mode=True, hook_approves=("Bash", "mcp__inline_comment"))),
    ("`claude -p --permission-mode dontAsk`", RunConfig(print_mode=True, permission_mode="dontAsk")),
    ("`claude -p`, the comment step fails with a network error", RunConfig(print_mode=True, hook_approves=("Bash", "mcp__inline_comment"), fail_at="post the findings")),
]


def main(argv: list[str]) -> None:
    print("== the job: " + "; ".join(f"{s.tool} ({'needs approval' if s.needs_approval else 'no approval'})" for s in JOB))
    for title, cfg in CASES:
        res = run(cfg)
        code = "none (killed)" if res.exit_code is None else str(res.exit_code)
        print(f"== {title}")
        for e in res.events:
            print(f"  {e}")
        print(f"  status: {res.status}; exit code: {code}; denied: {len(res.denied)}")
    print("== what `--output-format json` carries for the denied run (the pipeline reads the result, not only the exit code)")
    print("  " + json.dumps(json_output(run(CASES[2][1]))))


if __name__ == "__main__":
    main(sys.argv[1:])
