#!/usr/bin/env python3
"""Build the complete bilingual site into _site/.

    python3 scripts/build.py                     # CLEAN full build: sync, render en/ and es/, assemble
    python3 scripts/build.py --serve             # …then serve it under the GitHub Pages subpath
    python3 scripts/build.py --lang es           # incremental: re-render one language only
    python3 scripts/build.py --pages certifications/ccar-f/index.qmd   # incremental: just these pages (both languages)
    python3 scripts/build.py --assets-only       # incremental: re-sync shared/ (CSS, JS, data) into _site/
    python3 scripts/build.py --assemble-only     # rewrite root files (redirect, 404, page map)

Incremental modes are for minor changes during development. Note: on the Windows-mounted
filesystem each `--pages` render costs ~50 s (Quarto project overhead), so prefer
`--assets-only` for CSS/JS/data changes. Domain, Gate and phase
checkpoints always use the clean full build (no flags).

Output layout (mirrors GitHub Pages):
    _site/index.html       language redirect (stored preference, else English)
    _site/404.html         bilingual not-found page
    _site/page-map.json    list of pages per language (used by the language switcher)
    _site/en/…  _site/es/… two independent Quarto sites, each with its own search index
                           (rendered into en/_site and es/_site, then copied here)
"""
from __future__ import annotations

import argparse
import re
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "_site"
LANGS = ("en", "es")
sys.path.insert(0, str(ROOT / "scripts"))
from sync_shared import sync  # noqa: E402

REDIRECT_HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Claude Certification Learning Hub</title>
<meta name="robots" content="noindex">
<link rel="alternate" hreflang="en" href="en/">
<link rel="alternate" hreflang="es" href="es/">
<script>
  // English by default on the first visit; afterwards the language the reader chose.
  (function () {
    var lang = "en";
    try {
      var s = JSON.parse(localStorage.getItem("cch.v1") || "{}");
      if (s && s.prefs && (s.prefs.lang === "es" || s.prefs.lang === "en")) lang = s.prefs.lang;
    } catch (e) {}
    location.replace(lang + "/" + location.hash);
  })();
</script>
<noscript><meta http-equiv="refresh" content="0; url=en/"></noscript>
<style>body{font-family:system-ui,sans-serif;background:#FBF8F3;color:#29251F;display:grid;place-items:center;align-content:center;gap:8px;min-height:100vh;margin:0;padding:16px;box-sizing:border-box}a{color:#A3452A}.preview{background:#F3E3DA;color:#29251F;padding:8px 12px;max-width:34rem;text-align:center;font-size:.9rem}</style>
</head>
<body>__BANNER__<p><a href="en/">English</a> · <a href="es/" lang="es">Español</a></p></body>
</html>
"""

NOT_FOUND_HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Page not found · Claude Certification Learning Hub</title>
<style>
  :root{--bg:#FBF8F3;--fg:#29251F;--muted:#675E55;--accent:#A3452A;--soft:#F3E3DA}
  @media (prefers-color-scheme: dark){:root{--bg:#1A1816;--fg:#EDE6DC;--muted:#B6AB9E;--accent:#E39272;--soft:#3A2920}}
  .preview{background:var(--soft);color:var(--fg);padding:8px 12px;font-size:.9rem}
  body{font-family:system-ui,sans-serif;background:var(--bg);color:var(--fg);display:grid;place-items:center;min-height:100vh;margin:0;padding:16px}
  main{max-width:34rem}h1{font-family:Georgia,serif}a{color:var(--accent);font-weight:600}p{color:var(--muted)}
</style>
</head>
<body><main>
__BANNER__
<h1>Page not found · Página no encontrada</h1>
<p>The page you requested does not exist or has moved. · La página solicitada no existe o cambió de ubicación.</p>
<p><a id="en" href="en/">English home</a> · <a id="es" href="es/" lang="es">Inicio en español</a></p>
</main>
<script>
  // 404.html is served for any missing path; compute the site root from the URL.
  (function () {
    var m = location.pathname.match(/^(.*?\\/)(en|es)\\//);
    var root = m ? m[1] : (location.pathname.indexOf("/claude-certification-hub/") === 0 ? "/claude-certification-hub/" : "/");
    document.getElementById("en").href = root + "en/";
    document.getElementById("es").href = root + "es/";
  })();
</script>
</body>
</html>
"""


PREVIEW_BANNER = (
    '<div class="preview" role="note"><p><strong>Preview · Work in progress.</strong> Content is agent-reviewed, not human-validated. Unofficial.</p>'
    '<p lang="es"><strong>Vista previa · En construcción.</strong> Contenido revisado por agentes, sin validación humana. No oficial.</p></div>'
)

# What the deployed site needs from _shared/. Everything else (review records, example code,
# SCSS sources, include templates, unused modules) stays in the repository only.
PUBLISHED_FILES = re.compile(
    r"css/site\.css|images/[\w-]+\.svg|js/(?:[\w-]+|exam/grader)\.js|data/i18n/(?:en|es)\.json|"
    r"data/certifications/registry\.json|data/ccar-f/(?:blueprint|questions|glossary|flashcards)\.json|"
    r"data/ccar-f/units/ts-[\d.]+\.json")
QUESTION_FIELDS = ("question_id", "certification_id", "scenario_id", "domain_id", "task_statement_ids", "difficulty",
                   "question_type", "selection_count", "question_en", "question_es", "options", "correct_option_ids",
                   "explanation_en", "explanation_es", "distractor_explanations", "source_references", "scope")
REFERENCE_FIELDS = ("source", "ref", "pages", "url")
UNIT_FIELDS = ("id", "domain_id", "path", "sections", "objectives", "exercises", "competence", "mastery")


def keep(record: dict, fields: tuple[str, ...]) -> dict:
    return {k: record[k] for k in fields if k in record}


def published_data(rel: str, data: dict) -> dict:
    """Reduce one data file to what the pages and browser code read (allowlists, so new
    internal fields are not published by default). Idempotent."""
    if rel == "data/ccar-f/questions.json":
        return {**keep(data, ("schema_version",)), "questions": [
            {**keep(q, QUESTION_FIELDS), "source_references": [keep(r, REFERENCE_FIELDS) for r in q["source_references"]]}
            for q in data["questions"]]}
    if rel.startswith("data/ccar-f/units/"):
        unit = keep(data, UNIT_FIELDS)
        unit["exercises"] = [keep(e, ("id",)) for e in unit.get("exercises", [])]
        unit["competence"] = keep(unit.get("competence", {}), ("criteria",))
        unit["mastery"] = keep(unit.get("mastery", {}), ("knowledge_threshold",))
        return unit
    if rel == "data/ccar-f/flashcards.json":
        return keep(data, ("schema_version", "cards"))
    if rel == "data/ccar-f/blueprint.json":
        return {**data, "source": keep(data["source"], ("title", "version", "effective", "pages"))}
    return data


def sanitise(shared: Path) -> None:
    """Prune and reduce one assembled _shared/ tree (never the sources in shared/)."""
    for path in sorted(shared.rglob("*"), reverse=True):  # children before their directories
        rel = path.relative_to(shared).as_posix()
        if path.is_dir():
            if not any(path.iterdir()):
                path.rmdir()
        elif not PUBLISHED_FILES.fullmatch(rel):
            path.unlink()
        elif rel.startswith("data/") and path.suffix == ".json":
            data = published_data(rel, json.loads(path.read_text(encoding="utf-8")))
            path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def prepare(lang: str) -> None:
    """Sync shared/ and generate the include fragments BEFORE Quarto scans the project.

    Quarto resolves includes while listing project inputs, before its pre-render hook runs,
    so a fresh checkout (no <lang>/_generated/) would fail without this step."""
    from sync_shared import generate_includes, generate_code_fragments
    sync(lang)
    generate_includes(lang)
    generate_code_fragments(lang)


def render(lang: str) -> None:
    """Render one language project into <lang>/_site, then copy it to _site/<lang>/."""
    print(f"[build] quarto render {lang}/", flush=True)
    subprocess.run(["quarto", "render"], cwd=ROOT / lang, check=True)
    shutil.copytree(ROOT / lang / "_site", SITE / lang)


def missing_assets(page: Path) -> list[str]:
    """Local stylesheets and scripts that a rendered page references but that do not exist.

    A partial render can exit 0 and still leave a page without them."""
    html = page.read_text(encoding="utf-8")
    refs = re.findall(r'<link\b[^>]*?\bhref="([^"]+\.s?css)"', html)
    refs += re.findall(r'<script\b[^>]*?\bsrc="([^"]+)"', html)
    local = [r for r in refs if not re.match(r"(?:[a-z]+:|//|/)", r)]
    missing = [r for r in local if not (page.parent / r.split("?")[0]).exists()]
    if not any("_shared/" in r for r in local):
        missing.append("(no reference to the _shared/ assets)")
    return sorted(set(missing))


def page_map() -> dict:
    pages = {}
    for lang in LANGS:
        base = SITE / lang
        pages[lang] = sorted(
            p.relative_to(base).as_posix()
            for p in base.rglob("*.html")
            if not p.relative_to(base).as_posix().startswith(("_shared/", "site_libs/"))
        )
    return {"version": 1, "pages": pages}


def assemble() -> None:
    # Every build mode ends here, so incremental re-syncs are reduced too.
    for lang in LANGS:
        sanitise(SITE / lang / "_shared")
    (SITE / "index.html").write_text(REDIRECT_HTML.replace("__BANNER__", PREVIEW_BANNER), encoding="utf-8")
    (SITE / "404.html").write_text(NOT_FOUND_HTML.replace("__BANNER__", PREVIEW_BANNER), encoding="utf-8")
    (SITE / ".nojekyll").write_text("", encoding="utf-8")
    (SITE / "page-map.json").write_text(json.dumps(page_map(), indent=1), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--serve", action="store_true", help="serve _site/ under /claude-certification-hub/ after building")
    ap.add_argument("--port", type=int, default=4321)
    ap.add_argument("--assemble-only", "--skip-render", dest="assemble_only", action="store_true",
                    help="only re-assemble root files (assumes rendered trees)")
    ap.add_argument("--lang", choices=LANGS, help="incremental: render only this language")
    ap.add_argument("--pages", nargs="+", metavar="QMD", help="incremental: render only these pages (paths inside the language project)")
    ap.add_argument("--assets-only", action="store_true", help="incremental: re-sync shared/ into _site/<lang>/_shared")
    args = ap.parse_args()
    langs = [args.lang] if args.lang else list(LANGS)

    if args.assets_only:
        for lang in langs:
            sync(lang)
            target = SITE / lang / "_shared"
            if target.exists():
                shutil.rmtree(target)
            shutil.copytree(ROOT / lang / "_shared", target)
        print("[build] assets re-synced (incremental)")
    elif args.pages:
        for lang in langs:
            sync(lang)
            from sync_shared import generate_includes, generate_code_fragments
            generate_includes(lang)
            generate_code_fragments(lang)
            for page in args.pages:  # `quarto render` takes one input file per call
                subprocess.run(["quarto", "render", page], cwd=ROOT / lang, check=True)
            for page in args.pages:
                html = Path(page).with_suffix(".html")
                (SITE / lang / html).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / lang / "_site" / html, SITE / lang / html)
        broken = {}
        for lang in langs:
            for page in args.pages:
                target = SITE / lang / Path(page).with_suffix(".html")
                if missing := missing_assets(target):
                    broken[f"{lang}/{page}"] = missing
        if broken:
            for name, missing in broken.items():
                print(f"[build] ERROR {name}: missing assets: {', '.join(missing[:4])}", file=sys.stderr)
            return 1
        print("[build] pages re-rendered (incremental; search index not rebuilt)")
    elif args.lang:
        prepare(args.lang)
        if (SITE / args.lang).exists():
            shutil.rmtree(SITE / args.lang)
        SITE.mkdir(exist_ok=True)
        render(args.lang)
    elif not args.assemble_only:
        if SITE.exists():
            shutil.rmtree(SITE)
        SITE.mkdir()
        for lang in LANGS:
            prepare(lang)
            render(lang)
    assemble()
    print(f"[build] site assembled in {SITE.relative_to(ROOT)}/")
    if args.serve:
        from serve import serve
        serve(args.port)
    return 0


if __name__ == "__main__":
    sys.exit(main())
