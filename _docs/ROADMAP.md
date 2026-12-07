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

## Mandatory Gate 3 blocker: X-29 (scope of the affected units)

The guide's out-of-scope section, as extracted, contains entries that match 13 task-statement titles (see `_docs/DISCREPANCIES.md`, X-29, and run `python3 scripts/x29_report.py`). Until the author resolves it with the exam provider or by inspecting the rendered PDF pages:
- Gate 3 stays closed.
- Exam coverage of the affected units is described as unconfirmed on the site.
- Questions of the affected units must not enter a scored simulator; with them excluded, the eligible pool is 152 of 295 (scenario 2 would have 11). This also deepens the simulator feasibility risk.
- Labs, simulator and planner work should wait for the resolution or be limited to unaffected content.
