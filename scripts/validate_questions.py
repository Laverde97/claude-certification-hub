#!/usr/bin/env python3
"""Structural validation of the question bank (step 1 of the review pipeline).

    python3 scripts/validate_questions.py            # report; exit 1 on errors
    python3 scripts/validate_questions.py --promote  # also mark passing drafts "structurally-validated"

This checks structure only. Technical, pedagogical and bilingual quality are judged by
independent reviewers (see _docs/QUESTION_REVIEW.md); passing here is never presented as
a quality judgement.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BANK = ROOT / "shared/data/ccar-f/questions.json"
BLUEPRINT = ROOT / "shared/data/ccar-f/blueprint.json"
UNITS = ROOT / "shared/data/ccar-f/units"


def norm(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.lower())
    return re.sub(r"[^a-z0-9 ]+", "", re.sub(r"\s+", " ", text)).strip()


def eligibility_errors(q: dict) -> list[str]:
    """Rules for scope / simulator_eligible. A complementary question can never be eligible for
    the official-format simulator; a docs-only question is complementary by definition."""
    errs = []
    if q.get("scope") not in ("exam-core", "complementary"):
        errs.append("scope must be exam-core or complementary")
    if q.get("scope") == "complementary" and q.get("simulator_eligible"):
        errs.append("complementary questions must not be simulator_eligible")
    if q.get("scope") == "exam-core" and not q.get("simulator_eligible"):
        errs.append("exam-core questions should be simulator_eligible (or reclassify as complementary)")
    if q.get("content_basis") == "docs" and q.get("scope") != "complementary":
        errs.append("content_basis 'docs' (beyond the guide) requires scope complementary")
    if not q.get("metadata_log"):
        errs.append("metadata_log must record the scope classification")
    return errs


def validate(bank: dict) -> tuple[list[str], list[str]]:
    """Return (errors, warnings)."""
    errors, warnings = [], []
    bp = json.loads(BLUEPRINT.read_text(encoding="utf-8"))
    ts_ids = {t["id"]: d["id"] for d in bp["domains"] for t in d["task_statements"]}
    scenarios = {s["id"] for s in bp["scenarios"]}
    units = {u["id"]: u for u in (json.loads(p.read_text(encoding="utf-8")) for p in UNITS.glob("*.json"))}

    qs = bank["questions"]
    ids = Counter(q["question_id"] for q in qs)
    errors += [f"duplicate question_id {i}" for i, n in ids.items() if n > 1]
    for lang in ("en", "es"):
        stems = Counter(norm(q[f"question_{lang}"]) for q in qs)
        errors += [f"duplicate {lang} stem: {s[:60]}…" for s, n in stems.items() if n > 1]

    for q in qs:
        qid = q["question_id"]
        opt_ids = [o["id"] for o in q["options"]]
        if len(set(opt_ids)) != len(opt_ids):
            errors.append(f"{qid}: duplicate option ids")
        if opt_ids != sorted(opt_ids):
            warnings.append(f"{qid}: option ids are not in order")
        for c in q["correct_option_ids"]:
            if c not in opt_ids:
                errors.append(f"{qid}: correct option {c!r} does not exist")
        if q["selection_count"] != len(q["correct_option_ids"]):
            errors.append(f"{qid}: selection_count {q['selection_count']} != {len(q['correct_option_ids'])} correct options")
        expected_type = "multiple" if q["selection_count"] > 1 else "single"
        if q["question_type"] != expected_type:
            errors.append(f"{qid}: question_type should be {expected_type}")
        if q["selection_count"] > 1:
            for lang, word in (("en", f"select {q['selection_count']}"), ("es", f"selecciona {q['selection_count']}")):
                if word not in q[f"question_{lang}"].lower():
                    errors.append(f"{qid}: {lang} stem must state how many to select ({word!r})")
        distractors = set(opt_ids) - set(q["correct_option_ids"])
        if set(q["distractor_explanations"]) != distractors:
            errors.append(f"{qid}: distractor_explanations must cover exactly {sorted(distractors)}")
        for o in q["options"]:
            if norm(o["text_en"]) == norm(o["text_es"]):
                errors.append(f"{qid}/{o['id']}: option not translated")
        if norm(q["question_en"]) == norm(q["question_es"]) or norm(q["explanation_en"]) == norm(q["explanation_es"]):
            errors.append(f"{qid}: stem or explanation not translated")
        for t in q["task_statement_ids"]:
            if t not in ts_ids:
                errors.append(f"{qid}: unknown task statement {t}")
            elif ts_ids[t] != q["domain_id"]:
                errors.append(f"{qid}: {t} does not belong to {q['domain_id']}")
            elif t in units:
                valid_ks = {k["id"] for k in units[t]["knowledge_skills"]}
                for k in q["ks_ids"]:
                    if k not in valid_ks:
                        errors.append(f"{qid}: ks id {k} not in unit {t}")
        if q["scenario_id"] not in scenarios:
            errors.append(f"{qid}: unknown scenario {q['scenario_id']}")
        for lang in ("en", "es"):
            lens = {o["id"]: len(o[f"text_{lang}"]) for o in q["options"]}
            key = max(lens[c] for c in q["correct_option_ids"])
            longest_distractor = max(v for k, v in lens.items() if k not in q["correct_option_ids"])
            if key > 1.08 * longest_distractor:
                warnings.append(f"{qid}/{lang}: a correct option is >8 % longer than every distractor (length cue)")
        if not any(r["source"] == "guide" for r in q["source_references"]):
            warnings.append(f"{qid}: no exam-guide reference")
        # Curricular eligibility (administrative metadata, outside content_hash).
        for e in eligibility_errors(q):
            errors.append(f"{qid}: {e}")
        last = q["metadata_log"][-1] if q.get("metadata_log") else None
        if last and last["checks"].get("agent") != "pass":
            warnings.append(f"{qid}: latest scope change not yet confirmed by an independent agent")

    # Answer-position and length patterns across the bank (cueing).
    multi_keys = Counter("+".join(sorted(q["correct_option_ids"])) for q in qs if q["selection_count"] > 1)
    for k, n in multi_keys.items():
        if n > 1 and n == sum(multi_keys.values()) and n >= 3:
            warnings.append(f"all multiple-response questions share the key {k}")
    longest = sum(1 for q in qs if max(len(o["text_en"]) for o in q["options"] if o["id"] in q["correct_option_ids"])
                  >= max(len(o["text_en"]) for o in q["options"]))
    if qs and longest / len(qs) > 0.5:
        warnings.append(f"the correct option is the longest in {longest}/{len(qs)} questions (length cue)")

    # Coverage: every knowledge/skill item of every authored unit has at least one question.
    for uid, unit in units.items():
        covered = {k for q in qs if uid in q["task_statement_ids"] for k in q["ks_ids"]}
        for k in unit["knowledge_skills"]:
            if k["id"] not in covered:
                errors.append(f"{uid}: knowledge/skill item {k['id']} has no question")
        n = sum(1 for q in qs if uid in q["task_statement_ids"])
        if n < 10:
            errors.append(f"{uid}: only {n} questions (minimum 10 for an authored unit)")
    return errors, warnings


def main() -> int:
    bank = json.loads(BANK.read_text(encoding="utf-8"))
    errors, warnings = validate(bank)
    for w in warnings:
        print(f"WARN  {w}")
    for e in errors:
        print(f"ERROR {e}")
    print(f"{len(bank['questions'])} questions · {len(errors)} errors · {len(warnings)} warnings")
    if not errors:  # record the automated eligibility check on pending scope changes
        changed = False
        for q in bank["questions"]:
            for entry in q.get("metadata_log", []):
                if entry["checks"]["automated"] == "pending":
                    entry["checks"]["automated"] = "pass"
                    changed = True
        if changed:
            BANK.write_text(json.dumps(bank, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print("recorded automated eligibility checks")
    if "--promote" in sys.argv and not errors:
        today = dt.date.today().isoformat()
        for q in bank["questions"]:
            if q["review_status"] == "draft":
                q["review_status"] = "structurally-validated"
                q["review_log"].append({"step": "structurally-validated", "reviewer_type": "automated", "date": today,
                                        "result": "pass", "notes": "scripts/validate_questions.py"})
        BANK.write_text(json.dumps(bank, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("promoted passing drafts to structurally-validated")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
