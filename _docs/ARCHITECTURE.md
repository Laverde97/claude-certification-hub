# Architecture

Status: Phase 1 implemented (2026-11-25). Decisions below are in force unless superseded in `CHANGELOG.md`.

## 1. Goals and constraints

- Static site on GitHub Pages under `/claude-certification-hub/`: no backend, authentication, remote database or paid API dependency for essential features.
- Complete, equivalent English and Spanish versions; English is the default on first visit.
- Language-independent progress stored only in the browser.
- New certifications can be added without redesigning anything.

## 2. Bilingual architecture

### 2.1 Two Quarto projects plus one shared layer

```text
_quarto-common.yml ─┐ (metadata-files)
                    ├─ en/_quarto.yml  lang: en · EN navbar/sidebar · own search.json → en/_site → _site/en/
                    └─ es/_quarto.yml  lang: es · ES navbar/sidebar · own search.json → es/_site → _site/es/
shared/ ──(scripts/sync_shared.py)──► en/_shared/, es/_shared/   (identical, git-ignored)
shared/data/ccar-f/blueprint.json ──► en/_generated/*.md, es/_generated/*.md (task-statement & scenario lists)
scripts/build.py ──► _site/{index.html (redirect), 404.html, page-map.json, .nojekyll, en/, es/}
```

**Why two projects.** A single Quarto website has one navbar, one sidebar set, one `lang` and one `search.json`. Translated menus, correct `<html lang>` and per-language search results therefore need separate projects. With two projects the search indexes are separated natively, so no custom result filter is required. This was verified: `tests/integration/test_site.py::test_html_lang_and_separate_search_index` and the e2e search tests.

**Why a copy step.** Quarto rewrites relative asset paths only for files inside the project. `sync_shared.py` therefore copies `shared/` into each project as `_shared/`. It runs as the Quarto `pre-render` hook and from `build.py`. The copies are generated and git-ignored; `shared/` is the single source. Development files (`*.test.js`) are excluded from the copy.

**Why each project renders into its own `_site`.** Quarto 1.9 warns about ("strange behavior may result") and refuses to clean an `output-dir` outside the project. Each project therefore renders to `<lang>/_site`, and `build.py` copies the result into the root `_site/<lang>/`.

**JavaScript loading.** `shared/includes/loader.html` is included after the body of every page. It reads Quarto's `<meta name="quarto:offset">` and injects `<offset>_shared/js/main.js` as an ES module. This works at any depth and under any subpath without hard-coded URLs.

### 2.2 Mirroring rules (enforced by tests)

- Same set of `.qmd` pages at the same relative paths.
- Every section heading has an **explicit** ID that is identical in both languages (`## Bucles agénticos {#agentic-loops}`), so anchors survive a language switch.
- Same front-matter keys, `data-cch` components, includes and internal links, in the same order.
- The navbar and sidebar have identical targets with translated labels. Each `site-url` ends in `/en/` or `/es/`.
- Spanish word count ≥ 85 % of English. This only detects truncation and is not a quality measure.

### 2.3 Language switcher

`shared/js/paths.js` (pure, unit-tested) and `main.js`:

1. The language root is `new URL(quarto:offset, location)`, for example `…/claude-certification-hub/en/`. The site root is its parent.
2. The relative page path is taken from the current URL. Directory URLs are normalised to `index.html`.
3. `page-map.json` (built by `build.py`) gives the pages that exist in the target language. If the page is missing, the switcher goes to the nearest **ancestor** index and drops the anchor. It reaches the home page only if nothing else exists.
4. On click, the live URL is recomputed (so the current `#anchor` is kept), `prefs.lang` is saved to the store, and the browser navigates.
5. The control is injected beside the brand, outside the collapsible menu, so it is visible at every width.
6. The root `index.html` redirects to the stored `prefs.lang`, or to English on first visit. Pages never redirect by themselves.

If `page-map.json` is unavailable (e.g. `quarto preview` of one language), the switcher maps the path directly.

### 2.4 UI strings

`shared/data/i18n/{en,es}.json` contain identical keys, and every JS component uses `t(key, vars)`. The tests check identical key sets, identical placeholders, that no Spanish value equals its English value (except all-caps codes), and that every key used in JS exists.

## 3. Progress store

`shared/js/store.js`, schema in `schemas/progress.schema.json`.

- One key, `localStorage["cch.v1"]`, with `schemaVersion: 1`.
- Collections are keyed by canonical ID only: `certifications`, `units`, `objectives`, `labs`, `questions`, `flashcards`, `bookmarks`, `studyPlan`, `attempts`, `studyLog`, `prefs`. A unit completed in Spanish is therefore completed in English.
- Every update is validated, and invalid updates throw without changing state. Keys that look sensitive (`apiKey`, `token`, `password`, …) are rejected.
- An unreadable snapshot is copied to `cch.v1.corrupt.<timestamp>` and the user is notified. Data is never silently discarded.
- Export and import use JSON (`{app, exportedAt, data}`). Import validates before replacing anything.
- Reset requires confirmation and keeps `prefs`.
- If storage is blocked, an in-memory fallback is used and a warning is shown.
- A `storage` event listener refreshes state changed in another tab.

**Four learning dimensions** (`shared/js/unit.js`). Reading a unit is not mastering it:

| Dimension | Evidence | Key |
|---|---|---|
| Content studied | Sections marked studied and objectives self-assessed | `objectives["<ts>:sec:*"]`, `["<ts>:obj:*"]` |
| Exercises completed | Each graded exercise marked completed | `objectives["<ts>:ex:*"]` |
| Knowledge assessed | Practice questions correct on the last attempt (mastery threshold 80 %, an unofficial pedagogical criterion) | `questions["q-*"]` |
| Competence demonstrated | Integrative-activity criteria self-assessed as met | `objectives["<ts>:comp:*"]` |

`units["<ts>"]` stores `done` (content studied) and `mastered` (all four dimensions). The hub counts units *studied*; mastery is reported separately.

The Quarto colour-scheme preference is stored by Quarto itself (`quarto-color-scheme`). It is the same origin for both trees, so it persists across languages (e2e tested).

## 4. Canonical data

| File | Content | Schema |
|---|---|---|
| `shared/data/certifications/registry.json` | Certifications in the hub (CCAR-F only) | `schemas/registry.schema.json` |
| `shared/data/ccar-f/blueprint.json` | Exam facts, 5 domains, 30 TS, 6 scenarios, 4 exercises, guide pages, guide SHA-256 | `schemas/blueprint.schema.json` |
| `shared/data/ccar-f/coverage.json` | Coverage matrix per TS (unit, examples, exercises, labs, questions, statuses, rubric) | `schemas/coverage.schema.json` |
| `shared/data/i18n/*.json` | UI strings | key parity tests |

### Adding a certification

1. Confirm that an official exam guide with a version and effective date exists. If not, stop.
2. Add a registry entry and a `shared/data/<id>/blueprint.json` validated by the schema.
3. Create the mirrored `en/certifications/<id>/` and `es/certifications/<id>/` pages.
4. Add a sidebar to both `_quarto.yml` files and extend the tests.

## 5. Simulator design decisions (planned, Phase 4)

These are recorded here so they are never confused with official requirements:

| Official (guide v1.1) | Simulator decision |
|---|---|
| 60 items, 120 min, 4 of 6 scenarios, MC + MR | Same |
| Approximate domain weights | Target quota of 16/11/12/12/9 items. For each of the 15 scenario combinations the deviation is *reported*, and questions are never mis-tagged to meet it |
| Scaled score, cut 720, no public conversion | Percent correct plus an unofficial readiness band; no scaled-score estimate |

**Eligibility (binding).** The official-format simulator draws only from `officialPool()` (`shared/js/exam/pool.js`): `scope == "exam-core"`, `simulator_eligible == true`, and a passed automated eligibility check on the latest scope classification. Complementary questions, which go beyond the guide, are available only in the advanced study mode (`studyPool(..., {includeComplementary: true})`).
- `scope` and `simulator_eligible` are administrative metadata. They are **outside** `content_hash`, so reclassifying a question does not invalidate its content review.
- Every change to them is appended to `metadata_log` with a reason, an automated check (`validate_questions.py`) and an independent agent check against the guide's scope.
- Tests guarantee that no complementary question reaches the official pool, including forged or unchecked items.

The attempt state (seed, question and option order, answers, flags, absolute deadline) lives in the store. Switching language rehydrates it, so the order, the answers and the remaining time are kept.

## 6. Build modes

`scripts/build.py` without flags is the **clean full build** (~5.5 min on the Windows-mounted filesystem). It is required at every domain, Gate and phase checkpoint. For minor changes during development there are incremental modes:

- `--assets-only`: re-sync `shared/` (CSS, JS, data);
- `--pages <qmd…>`: re-render the given pages in both languages; the search index is not rebuilt;
- `--lang en|es`: re-render one tree;
- `--assemble-only`: rewrite the root files only.

## 7. Quality gates

See `ROADMAP.md`: Gate 1 (visual), Gate 2 (TS 1.1 academic), Gate 3 (publication).
