#!/usr/bin/env python3
"""Screen repository text for closeness to the exam guide.

    python3 scripts/paraphrase_check.py ts-2.1 [ts-2.2 ...]   # knowledge/skills items
    python3 scripts/paraphrase_check.py --all [--root DIR]    # every unit and every text file

Item mode: the share of an item's EN word 4-grams that also occur in the guide; 0.30 fails.
--all adds a run screen: any run of RUN_LIMIT or more consecutive words shared with the
guide fails, after removing the domain and scenario names in blueprint.json and the
short ALLOWED phrases (product names, the guide's own title).

This is a screen, not proof: it cannot see translation or close adaptation, which need a
reader. The guide extract is read from _private/guide_text.txt (git-ignored); without it
the script exits 0 and says it skipped.
"""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUN_LIMIT = 10
ALLOWED = ("claude code the claude agent sdk the claude api and",
           "claude certified architect foundations exam guide version 1 1 effective november 2026",
           "architect foundations exam guide version 1 1 effective november 2026")
args = sys.argv[1:]
target = ROOT
if "--root" in args:
    i = args.index("--root"); target = Path(args[i + 1]).resolve(); del args[i:i + 2]
whole = "--all" in args
args = [a for a in args if a != "--all"]
src = ROOT / "_private/guide_text.txt"
if not src.exists():
    print("skipped: _private/guide_text.txt not found (run scripts/extract_guide_text.py)"); sys.exit(0)

def words(s):
    return re.findall(r"[a-z0-9_]+", s.lower())

def grams(s, n=4):
    w = words(s); return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}

text = src.read_text(encoding="utf-8")
G = grams(text); bad = 0
if whole:
    args = sorted(p.stem for p in (target / "shared/data/ccar-f/units").glob("*.json"))
for ts in args:
    unit = json.loads((target / f"shared/data/ccar-f/units/{ts}.json").read_text(encoding="utf-8"))
    for k in unit["knowledge_skills"]:
        g = grams(k.get("en") or k.get("text_en") or ""); r = len(g & G) / max(1, len(g))
        bad += r >= 0.30
        if not whole or r >= 0.30:
            print(f"{ts} {k.get('id')}: {r:.2f}{'  <-- too close to the guide' if r >= 0.30 else ''}")
if whole:
    R = grams(text, RUN_LIMIT)
    bp = json.loads((target / "shared/data/ccar-f/blueprint.json").read_text(encoding="utf-8"))
    # Only domain and scenario names are kept as identifiers; task headings are our own.
    names = [x["title_en"] for key in ("domains", "scenarios") for x in bp.get(key, [])]
    skip = sorted({" ".join(words(n)) for n in names} | set(ALLOWED), key=len, reverse=True)
    git = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=target, capture_output=True, text=True)
    files = git.stdout.split("\n") if git.returncode == 0 else [p.relative_to(target).as_posix() for p in target.rglob("*")]
    scanned = hits = 0
    for f in files:
        p = target / f
        if not f or not p.is_file() or p.suffix not in {".qmd", ".md", ".json", ".py", ".js", ".mjs", ".yml", ".html", ".txt"}:
            continue
        if f.startswith(("_private/", "node_modules/", ".venv/", "_site/")) or f.endswith("package-lock.json"):
            continue
        scanned += 1
        joined = " ".join(words(p.read_text(encoding="utf-8", errors="ignore")))
        for name in skip:
            joined = joined.replace(name, "|")
        for segment in joined.split("|"):
            w = segment.split()
            i = 0
            while i <= len(w) - RUN_LIMIT:
                j = i
                while j <= len(w) - RUN_LIMIT and tuple(w[j:j + RUN_LIMIT]) in R:
                    j += 1
                if j > i:
                    hits += 1
                    print(f"{f}: {j - i + RUN_LIMIT - 1} words: {' '.join(w[i:i + 8])} …")
                    i = j + RUN_LIMIT - 1
                else:
                    i += 1
    bad += hits
    print(f"screened {len(args)} units and {scanned} files: {bad} finding(s); a screen, not proof of originality")
sys.exit(1 if bad else 0)
