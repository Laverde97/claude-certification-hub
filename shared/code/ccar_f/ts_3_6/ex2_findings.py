"""Example 2 — structured findings to inline comment payloads, including the missing `structured_output` case.

Run: python3 -m ccar_f.ts_3_6.ex2_findings
"""
from __future__ import annotations

import json
import sys

from .findings import NoStructuredOutput, cli_output, to_comments, validate
from .fixtures import BAD_FINDINGS, DIFF_LINES, FINDINGS_SCHEMA, GOOD_FINDINGS, PROSE_ONLY


def main(argv: list[str]) -> None:
    for title, produced in (("valid findings", GOOD_FINDINGS), ("findings with a bad severity and a missing line", BAD_FINDINGS), ("prose instead of findings", PROSE_ONLY)):
        print(f"== {title}")
        errs = validate(produced, FINDINGS_SCHEMA) if isinstance(produced, dict) else ["the model produced text, not an object"]
        for e in errs:
            print(f"  schema: {e}")
        out = cli_output(produced, FINDINGS_SCHEMA)
        print(f"  CLI output keys: {', '.join(sorted(out))}")
        print(f"  structured_output present: {'structured_output' in out}")
        try:
            posting = to_comments(out, DIFF_LINES)
        except NoStructuredOutput as exc:
            print(f"  pipeline: STOP: {exc}")
            print(f"  (the result text was '{out['result']}'; it is not parsed for findings)")
            continue
        for c in posting.inline:
            print("  inline payload: " + json.dumps(c))
        for s in posting.summary:
            print(f"  summary comment line (not on a changed line): {s}")


if __name__ == "__main__":
    main(sys.argv[1:])
