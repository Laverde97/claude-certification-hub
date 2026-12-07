#!/usr/bin/env python3
"""Copy the language-independent layer (shared/) into each language project as _shared/.

Quarto only rewrites relative asset paths for files inside a project, so each language
project receives an identical, git-ignored copy of shared/. The source of truth is always
shared/; never edit en/_shared or es/_shared by hand.

Runs automatically as the Quarto `pre-render` step and from scripts/build.py.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHARED = ROOT / "shared"
LANGS = ("en", "es")
# Development-only files that must not be published.
IGNORE = shutil.ignore_patterns("*.test.js", "__pycache__", "*.pyc", ".DS_Store")
CODE = SHARED / "code"
CODE_PACKAGES = ("ccar_f/ts_1_1", "ccar_f/ts_1_2", "ccar_f/ts_1_3", "ccar_f/ts_1_4", "ccar_f/ts_1_5", "ccar_f/ts_1_6", "ccar_f/ts_1_7", "ccar_f/ts_2_1", "ccar_f/ts_2_2", "ccar_f/ts_2_3", "ccar_f/ts_2_4", "ccar_f/ts_2_5", "ccar_f/ts_3_1", "ccar_f/ts_3_2", "ccar_f/ts_3_3", "ccar_f/ts_3_4", "ccar_f/ts_3_5", "ccar_f/ts_3_6", "ccar_f/ts_4_1", "ccar_f/ts_4_2", "ccar_f/ts_4_3", "ccar_f/ts_4_4", "ccar_f/ts_4_5", "ccar_f/ts_4_6", "ccar_f/ts_5_1", "ccar_f/ts_5_2", "ccar_f/ts_5_3", "ccar_f/ts_5_4", "ccar_f/ts_5_5", "ccar_f/ts_5_6")


def sync(lang: str) -> Path:
    """Replace <lang>/_shared atomically, so concurrent syncs (build.py and Quarto's
    pre-render) never see a half-copied tree."""
    dest = ROOT / lang / "_shared"
    # Temporary trees live OUTSIDE the Quarto project (<lang>/), so a render that scans the
    # project never sees a directory that is about to be renamed or deleted.
    work = ROOT / ".sync-tmp"
    work.mkdir(exist_ok=True)
    tmp = work / f"{lang}-new-{os.getpid()}"
    old = work / f"{lang}-old-{os.getpid()}"
    shutil.rmtree(tmp, ignore_errors=True)
    shutil.copytree(SHARED, tmp, ignore=IGNORE)
    try:
        dest.rename(old)                      # move the current tree aside (if any)
    except FileNotFoundError:
        pass
    try:
        tmp.rename(dest)
    except OSError:                           # another sync won the race: its tree is identical
        shutil.rmtree(tmp, ignore_errors=True)
    shutil.rmtree(old, ignore_errors=True)
    return dest


DOMAIN_NAMES = {"en": "Domain", "es": "Dominio"}
SCENARIO_HEAD = {
    "en": "| # | Scenario | Primary domains | Guide p. |\n|---|---|---|---|",
    "es": "| # | Escenario | Dominios principales | Guía p. |\n|---|---|---|---|",
}


PROGRESS_TEXT = {
    "en": {"domain": "Domain", "built": "Learning units built", "of": "of", "total": "Total",
           "questions": "Practice questions", "eligible": "Questions marked eligible for the exam simulator (not built yet)",
           "terms": "Glossary terms", "cards": "Flashcards",
           "note": "Reviewed by agents only: no human validation. No license has been granted yet."},
    "es": {"domain": "Dominio", "built": "Unidades de aprendizaje construidas", "of": "de", "total": "Total",
           "questions": "Preguntas de práctica", "eligible": "Preguntas marcadas como aptas para el simulador de examen (aún no construido)",
           "terms": "Términos del glosario", "cards": "Flashcards",
           "note": "Revisado solo por agentes: sin validación humana. Aún no se concede ninguna licencia."},
}


def progress_figures(bp: dict) -> dict:
    """Counts of what actually exists in shared/data (never hand-written in pages)."""
    data = SHARED / "data" / "ccar-f"
    load = lambda name: json.loads((data / name).read_text(encoding="utf-8"))
    questions = load("questions.json")["questions"]
    domains = {d["id"]: (sum((data / "units" / f'{t["id"]}.json').exists() for t in d["task_statements"]),
                         len(d["task_statements"])) for d in bp["domains"]}
    # Same rule as officialPool() in shared/js/exam/pool.js.
    eligible = sum(q["scope"] == "exam-core" and q["simulator_eligible"] is True
                   and bool(q.get("metadata_log")) and q["metadata_log"][-1].get("checks", {}).get("automated") == "pass"
                   for q in questions)
    return {"domains": domains, "built": sum(b for b, _ in domains.values()), "total": sum(n for _, n in domains.values()),
            "questions": len(questions), "eligible": eligible,
            "terms": len(load("glossary.json")["terms"]), "cards": len(load("flashcards.json")["cards"])}


def progress_fragment(lang: str, bp: dict) -> str:
    fig, t = progress_figures(bp), PROGRESS_TEXT[lang]
    lines = ["::: {.cch-figures}", "", f'| {t["domain"]} | {t["built"]} |', "|---|---|"]
    for d in bp["domains"]:
        built, total = fig["domains"][d["id"]]
        lines.append(f'| D{d["number"]} · {d[f"title_{lang}"]} | {built} {t["of"]} {total} |')
    lines += [f'| **{t["total"]}** | **{fig["built"]} {t["of"]} {fig["total"]}** |', ""]
    lines += [f'- {t[k]}: {fig[k]}' for k in ("questions", "eligible", "terms", "cards")]
    lines += ["", t["note"], "", ":::"]
    return "\n".join(lines) + "\n"


def generate_includes(lang: str) -> Path:
    """Write language-specific Markdown fragments derived from blueprint.json.

    Task-statement and scenario lists therefore have a single source of truth and cannot
    drift between the English and Spanish trees. Task headings are this project's own
    descriptions; the Spanish tree shows the English one with the Spanish one underneath.
    """
    bp = json.loads((SHARED / "data" / "ccar-f" / "blueprint.json").read_text(encoding="utf-8"))
    out = ROOT / lang / "_generated"
    out.mkdir(exist_ok=True)
    domains = {d["id"]: d for d in bp["domains"]}

    lines = []
    for d in bp["domains"]:
        title = d["title_en"] if lang == "en" else f'{d["title_en"]} · *{d["title_es"]}*'
        lines.append(f'### {DOMAIN_NAMES[lang]} {d["number"]} — {title} ({d["weight"]} %) {{#ts-list-{d["id"]}}}\n')
        lines.append("::: {.cch-ts-list}")
        for t in d["task_statements"]:
            extra = "" if lang == "en" else f'<br><small>{t["title_es"]}</small>'
            unit = SHARED / "data" / "ccar-f" / "units" / f'{t["id"]}.json'
            title = t["title_en"]
            if unit.exists():  # link authored units (project-root-relative; Quarto makes it relative)
                path = json.loads(unit.read_text(encoding="utf-8"))["path"]
                title = f'[{title}](/{path}index.qmd)'
            lines.append(f'- `{t["number"]}` {title}{extra} [p. {t["guide_pages"]}]{{.cch-pill}}')
        lines.append(":::\n")
    (out / "ccar-f-task-statements.md").write_text("\n".join(lines), encoding="utf-8")

    (out / "ccar-f-progress.md").write_text(progress_fragment(lang, bp), encoding="utf-8")

    rows = [SCENARIO_HEAD[lang]]
    for s in bp["scenarios"]:
        title = s["title_en"] if lang == "en" else f'{s["title_en"]}<br><small>{s["title_es"]}</small>'
        pills = " ".join(f'[D{domains[x]["number"]}]{{.cch-pill}}' for x in s["primary_domains"])
        rows.append(f'| {s["number"]} | {title} | {pills} | {s["guide_pages"]} |')
    (out / "ccar-f-scenarios.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
    return out


@lru_cache(maxsize=None)
def run_example(module: str) -> str:
    """Run one example in mock mode and return its real stdout (never hand-written)."""
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONHASHSEED": "0"}
    res = subprocess.run([sys.executable, "-m", module], cwd=CODE, env=env, capture_output=True,
                         text=True, timeout=120, check=True)
    return res.stdout


def generate_code_fragments(lang: str) -> None:
    """Wrap each source file of shared/code in a fenced block and capture example outputs.

    Pages include these fragments, so the code shown is byte-identical to the tested code
    in both languages, and every "expected output" block is the output of an actual run.
    """
    for package in CODE_PACKAGES:
        out_code = ROOT / lang / "_generated" / "code" / package
        out_run = ROOT / lang / "_generated" / "outputs" / package
        out_code.mkdir(parents=True, exist_ok=True)
        out_run.mkdir(parents=True, exist_ok=True)
        for src in sorted((CODE / package).glob("*.py")):
            rel = src.relative_to(CODE).as_posix()
            body = src.read_text(encoding="utf-8").rstrip("\n")
            (out_code / f"{src.stem}.md").write_text(f'```{{.python filename="{rel}"}}\n{body}\n```\n', encoding="utf-8")
            if re.match(r"ex\d", src.stem):
                module = f"{package.replace('/', '.')}.{src.stem}"
                output = run_example(module).rstrip("\n")
                (out_run / f"{src.stem}.md").write_text(f"::: {{.cch-output}}\n```{{.text}}\n$ python3 -m {module}\n{output}\n```\n:::\n", encoding="utf-8")


def main(argv: list[str]) -> int:
    langs = [a for a in argv if a in LANGS] or list(LANGS)
    for lang in langs:
        dest = sync(lang)
        gen = generate_includes(lang)
        generate_code_fragments(lang)
        print(f"[sync_shared] shared/ -> {dest.relative_to(ROOT)}; fragments -> {gen.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
