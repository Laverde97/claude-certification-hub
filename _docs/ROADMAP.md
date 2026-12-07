# Roadmap and acceptance criteria

## Phases and gates

| Phase | Scope | Exit criteria | State |
|---|---|---|---|
| 0 Audit & planning | Environment, guide read in full, reference repo analysed, curriculum extracted, architecture and gates | `blueprint.json` (30 TS, 5 domains, 6 scenarios, 4 exercises) validated; plan approved | **Done** 2026-11-25 |
| 1 Infrastructure & design | Repo, two Quarto projects, shared layer, theme, navbar/sidebar, ES/EN switcher, light/dark, home, hub, progress tools, tests, CI files | All suites pass; screenshots at 5 widths × EN/ES × light/dark | **Done** 2026-11-25 · Gate 1 approved by the author |
| 2 Curriculum | Verify X-01…X-07; **TS 1.1 reference unit → Gate 2**; then 29 units, 5 domain pages, 6 scenarios, study planner, references | Coverage matrix substantive for 30/30; rubric review per unit | **In progress**: Gate 2 closed on 2026-11-25. **Domains 1–3 closed** (2026-11-28/29). Domain 4: TS 4.1–4.4 accepted (2026-12-04; 22/30 units, rubric met by independent agents; 243 questions). **All 30 units built and accepted by agent review (2026-12-06; no human validation); curriculum implemented, exam coverage not confirmed (X-29).** Risk for Phase 4: sc-5 has the smallest eligible pool (35), and 152 questions remain if X-29 units are excluded; see `HANDOFF_READINESS.md`. |
| 3 Labs & practice | 4 labs (mock + optional live), notebooks, glossary, flashcards with spaced review | Lab tests pass in mock mode; live runs never executed without authorisation | Not started |
| 4 Assessment | ≥ 180 original bilingual questions through the six-status review pipeline; study, diagnostic, simulator, grading | Validators pass; all 15 scenario combinations produce 60 unique items, with deviations reported | Not started |
| 5 Dashboard & persistence | Per-domain statistics, hours, history, trends, migrations | e2e covers persistence, export/import, active exam across languages | Partially started (store, export/import/reset) |
| 6 Full audit | All tests, accessibility, privacy of tracked files and `_site`, bilingual equivalence, coverage | Audit report | Not started |
| 7 Publication prep | Final README, (internal document), action versions verified, final report → **Gate 3** | No push, remote creation, merge or deploy without authorisation | Not started |

## Final acceptance criteria (master prompt §27)

- [x] Independent local repository (no remote, no other repository touched)
- [x] Quarto site renders locally (both languages)
- [x] Navigation (9-item navbar, sidebar, breadcrumbs, search per language)
- [x] Professional, responsive interface with light/dark mode (Gate 1 approved)
- [x] ES/EN support infrastructure (parallel trees, switcher, shared progress)
- [ ] Five domains developed
- [~] Substantive coverage of the 30 task statements (22/30: Domains 1–3 and TS 4.1–4.4)
- [ ] Six scenarios developed
- [ ] Four main labs implemented
- [~] ≥ 180 original, reviewed questions (243 so far; 217 simulator-eligible)
- [ ] Functional 60-question simulator
- [~] Progress dashboard (overall progress, export/import/reset done; statistics pending)
- [x] Local persistence with export and import
- [~] Bilingual glossary (TS 1.1 terms)
- [~] Flashcards (TS 1.1)
- [~] Verifiable references (guide and official docs registered for the points verified so far)
- [x] Automated tests (initial suites)
- [x] Local render
- [x] Technical documentation (initial)
- [x] Sensitive files excluded
- [x] Workflows prepared (not executed; publication disabled)
- [x] No changes to other repositories
- [x] No unauthorised publication

## X-29 (closed 2026-12-07)

Resolved as a text-extraction reading-order artefact (AI-assisted visual verification, see `_docs/X29_TRIAGE.md`). It no longer blocks Gate 3 or the simulator.

## External audit of 2026-12-07: reconciliation and priorities

The audit (Claude App, on the published version) was treated as hypotheses and checked here.

| # | Finding | Verdict | Evidence / action |
|---|---|---|---|
| 1 | "null" shown below stems and explanations | **Confirmed**, wider than reported | Also in the unit-progress panel. Fixed (`shared/js/dom.js`), 8 browser tests fail before and pass after |
| 2 | X-29 is a PDF reading-order artefact | **Confirmed** | Rendered pages 39-42; closed |
| 3 | README says the site is not deployed | **Confirmed** | Fixed EN/ES, with other stale status lines |
| 4 | Domain counts 75/51/69/72/72; D1 and D2 under, D5 over | **Confirmed** (shares 22/15/20/21/21 % against 27/18/20/20/15) | Bank composition only; generated exams follow quotas |
| 5 | 22 multiple-response questions | **Confirmed** | All exam-core |
| 6 | Correct-option length imbalanced | **Partially correct** | Single-response keys are the longest option less often than chance (EN 14.8 % vs 26.9 %, ES 13.6 % vs 26.1 %): a weak "avoid the longest" cue, not "pick the longest" |
| 7 | Stored answer positions imbalanced | **Partially correct, no learner effect** | 77/94/80/66; practice shuffles options (tested). The simulator must shuffle too |
| 8 | questions.json about 1.2 MB per practice page | **Confirmed** | 1,163,642 bytes decoded, about 339 KB transferred |
| 9 | L/B/P/C badges not localised | **Confirmed** | `es/index.qmd` shows L/B/P/C beside Aprender, Construir, Practicar, Certificarse |
| 10 | Repeated status panels; navigation to unbuilt features | **Confirmed as description; author decision** | The progress include appears on 9 ES pages; labs, simulator, planner are in the navigation, labelled not built |
| 11 | Spanish page titles and metadata | **Partially correct** | Site and sidebar titles are the English product names ("Certification Hub"); page titles checked on the certification page only |
| 12 | Missing hreflang alternates | **Confirmed** for content pages | The root redirect page has them; content pages do not. With `noindex` the effect is small |
| 13 | Initial language selection | **Confirmed as behaviour; author decision** | Saved preference, otherwise English; browser language is ignored |
| 14 | Exam strategy page | **Confirmed absent; author decision** | Resources has only an index |
| 15 | Spanish word count | **Unverified** | The audit figure was not given to this project. Measured here: 243,929 words of prose in 170 `es/` source pages (front matter, code blocks and generated files excluded; a regex count), plus about 80,000 in the question bank |
| 16 | No human-approved questions | **Confirmed** | 0 of 339 |

### Priorities after this block
1. Publish the stabilised candidate (needs authorisation): it removes a visible defect and two false statements.
2. Write 3 to 6 genuine D3 questions for scenario 5 (needs authorisation), then implement the simulator (`SIMULATOR_FEASIBILITY.md`).
3. Human review workflow, so approvals can start early.
4. Express domain summaries and the initial diagnostic.
5. Lab 01, then Labs 04, 03, 02.
6. Presentation and performance: localised badges, per-unit question files, hreflang, navigation and status panels.
7. Full audit, licensing decision, Gate 3.

### Question-bank improvements (evidence-based; none applied)
Add D1 and D2 questions only where new learning objectives or angles justify them (priority below D3/scenario 5). When a question is next edited for another reason, let some keys be the longest option. Do not rewrite sound questions for statistics.

### Human review workflow (requirements; not implemented)
Versioned review schema; prioritised sample export (simulator-eligible first, then multiple-response, then lowest-confidence agent notes) in both languages; import of the author's decisions with reviewer, date, content hash and verdict; a substantive edit invalidates the human status (hash mismatch); agent and human statuses stay separate fields; public counts of human-reviewed items; nothing is ever approved on the author's behalf.

### Pedagogical features (requirements; not implemented)
Five short domain summaries (EN/ES, original, linked to units); a short initial diagnostic with equal items per domain, labelled as a diagnostic and not as a weighted mock; domain-level progress; simulator attempt history; flashcard due indicators; study planner using exam date and diagnostic result. No scaled-score estimate anywhere.

### Lab readiness after X-29
No lab is blocked by scope now. Order by reuse and dependencies: 01 (brief ready), 04, 03, 02 (Claude Code configuration needs a file-based simulation and the most new infrastructure). All use deterministic mocks and original scenarios.

