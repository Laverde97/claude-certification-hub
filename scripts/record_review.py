#!/usr/bin/env python3
"""Record one review step for a set of questions (agent or automated reviews only).

    python3 scripts/record_review.py --step technically-reviewed --reviewer agent \
        --notes "Fresh top-model agent, TS 2.1 round 1" q-0076 q-0077 ...

Steps must follow the pipeline order; a question is promoted only from the step just
before. "human-approved" can never be recorded here (the author sets it). Questions
regenerated with different content fall back to draft (see content_hash), so a review
recorded here applies only to the content that was reviewed.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BANK = ROOT / "shared/data/ccar-f/questions.json"
ORDER = ["draft", "structurally-validated", "technically-reviewed", "pedagogically-reviewed", "quality-assured"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--step", choices=ORDER[2:])
    ap.add_argument("--confirm-scope", action="store_true",
                    help="record that an independent agent confirmed the latest scope classification")
    ap.add_argument("--reviewer", required=True, choices=["agent", "automated"])
    ap.add_argument("--result", default="pass", choices=["pass", "pass-after-fix"])
    ap.add_argument("--notes", required=True)
    ap.add_argument("ids", nargs="+")
    a = ap.parse_args()
    bank = json.loads(BANK.read_text(encoding="utf-8"))
    by_id = {q["question_id"]: q for q in bank["questions"]}
    errors = [f"{i}: unknown" for i in a.ids if i not in by_id]
    if a.confirm_scope:
        if errors:
            print("\n".join(errors)); return 1
        for i in a.ids:
            chk = by_id[i]["metadata_log"][-1]["checks"]
            chk["agent"], chk["agent_notes"] = "pass", a.notes
        BANK.write_text(json.dumps(bank, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"scope confirmed: {len(a.ids)} questions"); return 0
    if not a.step:
        ap.error("--step is required unless --confirm-scope is given")
    prev = ORDER[ORDER.index(a.step) - 1]
    errors += [f"{i}: is {by_id[i]['review_status']}, needs {prev}" for i in a.ids
               if i in by_id and by_id[i]["review_status"] != prev]
    if errors:
        print("\n".join(errors))
        return 1
    today = dt.date.today().isoformat()
    for i in a.ids:
        q = by_id[i]
        q["review_status"] = a.step
        q["review_log"].append({"step": a.step, "reviewer_type": a.reviewer, "date": today,
                                "result": a.result, "notes": a.notes})
    BANK.write_text(json.dumps(bank, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{a.step}: {len(a.ids)} questions")
    return 0


if __name__ == "__main__":
    sys.exit(main())
