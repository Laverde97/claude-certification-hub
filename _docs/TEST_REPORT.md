# Test report

Statuses: **Passed** · **Failed** · **Not executed** · **Blocked**. Each run lists its command and counts. Three kinds of evidence are kept apart: **automated tests** (this file), **agent reviews** (`reviews/ts-1.1.md`, `QUESTION_REVIEW.md`) and **human validation**, of which there is none yet.

## Run 2026-12-07 — stabilisation after the external audit (snapshot on ext4, source (development commit))

Passed: build exit 0, 0 warnings; `pytest` 899 passed; `test:js` 28; `test:e2e` 383; `validate_questions` 339 questions, 0 errors, 0 warnings; `terminology` exit 0; `paraphrase_check --all` 0 findings over 30 units and 874 files (a screen, not proof). Defect regression: `tests/e2e/null-text.spec.js`, 8 tests, all failed on the released build (candidate 1a4eeee) and passed with the fixed JavaScript. Not executed: any model API call.

## Run 2026-12-06 — TS 5.6 published preview 1a4eeee and live check

Passed: standalone candidate on ext4 (build 0 warnings; pytest 895; test:js 26; test:e2e 375); `_site` audit (492 files; fonts 0, noindex on every page, forbidden types 0, personal data 0, trackers 0, scope-caveat anchor on both certification pages, old exam heading absent from the TS 5.6 pages). Live, anonymous: 491 files equal to the manifest (0 mismatches), 72,820 internal references (0 broken), browser flows in EN and ES (navigation, search, practice grading q-0332, flashcards with reload, progress across languages), hosts contacted only laverde97.github.io. One console line, "Failed to fetch", is the known aborted request on fast navigation. Simulator feasibility script: 4 unit tests passed on the dev tree. Not executed: any model API call; the simulator, labs and planner (not built).

## Run 2026-12-06 — TS 5.6 accepted, 30/30 units (snapshot on ext4)

Passed: full build exit 0 with 0 warnings; `pytest` 897 passed; `test:js` 26; `test:e2e` 375; `validate_questions` 339 questions, 0 errors, 0 warnings; `terminology`; `paraphrase_check --all` 0 findings over 30 units and 866 files after one flagged passage in `_docs/DISCREPANCIES.md` was reworded (a screen, not proof of originality); all 12 generated TS 5.6 example outputs (6 examples, EN and ES) equal fresh runs. `tests/unit/test_ts11_unit.py` timed out on the slow Windows drive during development and passed on ext4 inside the full suite. Not executed: any model API or Agent SDK call (all examples are simulations).

## Run 2026-12-06 — TS 5.5 published candidate 7e4e5d5 and live check

Passed: standalone candidate on ext4 (build 0 warnings; pytest 867; test:js 26; test:e2e 364); `_site` audit (480 files; fonts 0, noindex on every page, forbidden types 0, personal data 0, trackers 0, caveat anchor on both certification pages). Live, anonymous: 479 files equal to the manifest (0 mismatches), 69,020 internal references (0 broken), browser flows in EN and ES, hosts contacted only laverde97.github.io. One console line, "Failed to fetch", is the known aborted request on fast navigation. Not executed: any model API call.

## Run 2026-12-06 — TS 5.5 accepted (snapshot on ext4)

Passed: full build exit 0 with 0 warnings; `pytest` 867 passed; `test:js` 26; `test:e2e` 364; `validate_questions` 327 questions, 0 errors, 0 warnings; `terminology`; `paraphrase_check --all` 0 findings over 29 units and 839 files (a screen, not proof); all 12 generated example outputs (6 examples, EN and ES) equal fresh runs. The unreviewed unit failed one structural test while its 12 scope warnings were open; they cleared only after independent agent confirmation of scope (not a weakened test). Not executed: any model API or Agent SDK call.

## Run 2026-12-06 — TS 5.4 accepted (snapshot on ext4)

Passed: full build exit 0 with 0 warnings; `pytest` 837 passed; `test:js` 26; `test:e2e` 353; `validate_questions` 315 questions, 0 errors, 0 warnings; `terminology`; `paraphrase_check --all` 0 findings over 28 units and 815 files (a screen, not proof); all 12 generated example outputs (6 examples, EN and ES) equal fresh runs. The unreviewed unit failed one structural test while its 12 scope warnings were open; they cleared only after independent agent confirmation of scope (not a weakened test). Not executed: any model API or Agent SDK call.

## Run 2026-12-06 — TS 5.3 accepted (snapshot on ext4)

Passed: full build exit 0 with 0 warnings; `pytest` 808 passed; `test:js` 26; `test:e2e` 342; `validate_questions` 303 questions, 0 errors, 0 warnings; `terminology`; `paraphrase_check --all` 0 findings over 27 units and 791 files (a screen, not proof); all 12 generated example outputs (6 examples, EN and ES) equal fresh runs. An earlier run of the unreviewed unit failed one structural test because of 13 scope warnings; they cleared only after independent agent confirmation of scope (not a weakened test). Not executed: any model API or Agent SDK call.

## Run 2026-12-06 — TS 5.2 accepted (snapshot on ext4)

Passed: full build 0 warnings; `pytest` 783; `test:js` 26; `test:e2e` 331; `validate_questions` 291 questions, 0 errors, 0 warnings; terminology; `paraphrase_check --all` 0 findings over 26 units (a screen, not proof); the six regenerated example outputs equal fresh runs. Not executed: any model API call or Agent SDK call.

## Run 2026-12-06 — TS 5.1 accepted (snapshot on ext4)

Passed: full build 0 warnings; `pytest` 761; `test:js` 26; `test:e2e` 320; `validate_questions` 279 questions, 0 errors, 0 warnings; terminology; `paraphrase_check --all` 0 findings over 25 units (a screen, not proof). Not executed: any model API call.

## Run 2026-12-05 — TS 4.6 and Domain 4 closure

Passed: full build 0 warnings; `pytest` 740; `test:js` 26; `test:e2e` 309 on the second run (first run 308 passed, 1 failed: a stale glossary count in the new spec, corrected); `validate_questions` 267, 0 errors, 0 warnings; `paraphrase_check --all` 0 findings over 24 units (a screen, not proof). Not executed: any model API call.

## 2026-12-05 — TS 4.6 built, not reviewed

Isolated native copy (`_private/validate_native.sh`).

- **Passed:** build (0 warnings); `paraphrase_check.py --all` after rewording one callout (EN/ES), done after the build and suites, which were not rerun; `npm run test:js` 26; `npm run test:e2e` 309; `validate_questions.py` 267 questions, 0 errors; `terminology.py`; `paraphrase_check.py ts-4.6`.
- **Failed:** `uv run pytest` 739 passed, 1 failed: `test_ts11_unit.py::test_question_bank_passes_structural_validation`, which requires 0 warnings. The 12 warnings are the unconfirmed scope of q-0260–q-0271, pending independent review.
- **After the agent reviews' changes:** `validate_questions.py` 0 errors; `terminology.py`, `paraphrase_check.py` and the TS 4.6 and TS 3.6 unit tests (45) passed. Build, full pytest, JS and e2e not rerun.
- **Not executed:** re-review of the changes; human validation.

## Run 2026-12-05 — TS 4.5 accepted (snapshot on the native Linux filesystem)

Passed: full build 0 warnings; `pytest` 725; `test:js` 26; `test:e2e` 298; `validate_questions` 255 questions, 0 errors, 0 warnings; terminology; `paraphrase_check --all` 0 findings over 23 units (a screen, not proof). Not executed: any API or batch call.

## Run 2026-12-05 — no third-party fonts (snapshot on the native Linux filesystem)

Full build 0 warnings; `pytest` 706 passed (second and third attempts followed fixes to the new test and to the validation harness); `test:js` 26 passed; `test:e2e` 287 passed; 243 questions, 0 errors, 0 warnings.

Measured, same 688 unit tests: 1,752 s on the Windows-mounted drive against 20 s on the native filesystem.

## Run 2026-12-05 — web preview closure (snapshot of all uncommitted files, on the Linux filesystem)

| Suite | Result |
|---|---|
| Clean full build, warnings (ANSI-stripped) | 0 |
| `pytest` | 705 passed |
| `npm run test:js` | 26 passed |
| `npm run test:e2e` | 287 passed (first run) |

`validate_questions.py`: 243 questions, 0 errors, 0 warnings. `paraphrase_check.py --all`: 0 findings.

## Run 2026-12-05 — pre-publication closure (isolated worktree: previous commit + all uncommitted files)

| Suite | Run 1 | Run 2 (after the CSS fix) |
|---|---|---|
| Clean full build, warnings (ANSI-stripped) | 0 | 0 |
| `pytest` | 695 passed | 695 passed |
| `npm run test:js` | 26 passed | 26 passed |
| `npm run test:e2e` | 282 passed, **1 failed** | **283 passed** |

Run 1 found a real defect: at 375 px the TS 3.6 practice page overflowed because long commands in the options of q-0188 did not wrap. Fixed with a wrapping rule for code inside question cards. `validate_questions.py`: 243 questions, 0 errors, 0 warnings. `paraphrase_check.py --all`: 0 findings.

## Run 2026-12-04 — originality closure (isolated worktree: previous commit + all uncommitted closure files)

| Suite | Exit | Passed | Failed |
|---|---|---|---|
| Clean full build (0 warnings, ANSI-stripped) | 0 | — | 0 |
| `pytest` | 0 | **695** | 0 |
| `npm run test:js` | 0 | **26** | 0 |
| `npm run test:e2e`, run 1 | 1 | 282 | **1** |
| `npm run test:e2e`, run 2 | 1 | 279 | **4** |
| `npm run test:e2e`, run 3 | 0 | **283** | 0 |

- Run 1: a stale expectation in `unit32.spec.js` (it selected the old key of q-0142). The expected option was updated; the assertion is unchanged.
- Run 2: four accessibility tests of TS 1.4 and 1.5 hit the 30 s limit together. Alone they take 7–11 s and pass with 8 and with 4 workers, with 0 listen overflows. **Intermittent timeouts are therefore not resolved**: the earlier server fix removed dropped connections but not these stalls, whose cause is unknown. No timeout or assertion was changed.
- Run 3: all passed, 0 listen overflows.

`validate_questions.py`: 243 questions, 0 errors, 0 warnings. `paraphrase_check.py --all`: 0 findings.

## Run 2026-12-04 — originality remediation (isolated worktree: closure commit + all uncommitted remediation files)

| Suite | Command | Exit | Passed | Failed |
|---|---|---|---|---|
| Clean full build | `python3 scripts/build.py` | 0 | 0 warnings (ANSI-stripped) | 0 |
| Python | `pytest` | 0 | **693** | 0 |
| JavaScript | `npm run test:js` | 0 | **26** | 0 |
| End-to-end (first run) | `npm run test:e2e` | 0 | **283** | 0 |

Total **1002**. `validate_questions.py`: 243 questions, 0 errors, 0 warnings. `terminology.py`: exit 0. `paraphrase_check.py --all` (main tree, needs the private guide): 22 units, 652 files, 0 findings. The test server printed `BrokenPipeError` traces when the browser closed connections early; no test failed. No human validation.

## Diagnostic 2026-12-04 — intermittent Playwright timeouts

Machine: 16 logical CPUs, 19 GB. `site.spec` + `unit36.spec` (40 tests), kernel `ListenOverflows` counted around each run.

| `serve.py` listen backlog | Workers | Failed | Listen overflows | Wall time | Slowest test |
|---|---|---|---|---|---|
| 5 (default) | 8 | 0 | 16 | 31.6 s | 11.1 s |
| 5 (default) | 4 | 0 | 2 | 90.3 s | 29.6 s (limit 30 s) |
| 128 (fixed) | 8 | 0 | 0 | 30.7 s | 12.5 s |
| 128 (fixed) | 4 | 0 | 0 | 42.8 s | 8.6 s |

**Finding:** the test server dropped connections, and dropped connections are retried only after seconds. This is the **likely**, not proven, cause: neither original timeout reproduced here, and each row is a single run, so file-system caching may explain part of the wall-time differences (`_site/` is on a Windows mount). No assertion, timeout or worker count was changed, and no application defect was observed. If a timeout recurs, keep its trace.

## Run 2026-12-05 — TS 4.5 (native Linux copy of the uncommitted working tree, `_private/validate_native.sh`)

- **Passed:** clean build, 0 warnings; JS 26; e2e 298; `terminology.py` exit 0; `paraphrase_check.py ts-4.5` exit 0 and `--all` 0 findings.
- **Failed:** pytest 723 passed, 1 failed: `test_question_bank_passes_structural_validation` requires 0 warnings, and q-0248..q-0259 each warn that their scope is not yet confirmed by an independent agent. No review was recorded, so it stays failing until TS 4.5 is reviewed. `validate_questions.py`: 255 questions, 0 errors, 12 warnings.
- The first pytest pass had 2 failures (722 passed); one was a distractor explanation under 30 characters, then fixed. Pytest was repeated after `build.py --assets-only`; the full build, JS and e2e were **not repeated** after that one-sentence edit.
- **Not executed:** any API call or batch submission; independent or human review.

## Run 2026-12-04 — TS 4.4 (isolated temporary worktree: (development commit) + all uncommitted TS 4.4 files)

| Suite | Command | Passed | Failed | Not executed | Blocked |
|---|---|---|---|---|---|
| Clean full build | `python3 scripts/build.py` | ✓ 0 warnings | 0 | — | — |
| Python | `pytest` (project `.venv`) | **690** | 0 | 0 | 0 |
| JavaScript | `npm run test:js` | **26** | 0 | 0 | 0 |
| End-to-end, run 1 | `npm run test:e2e` | 282 | **1** | 0 | 0 |
| End-to-end, run 2 (same snapshot) | `npm run test:e2e` | **283** | 0 | 0 | 0 |

The run 1 failure was `unit36.spec.js` "no serious axe violations (en, dark)": the 30 s test timeout expired with 8 workers. The whole suite then passed. It is recorded as an **intermittent timeout**; its cause was not investigated and nothing was changed for it. This is the second such timeout in two snapshot runs (a different test each time).

During targeted validation, an incremental `--pages` render of EN page `02-self-correction-and-feedback` failed (Quarto FATAL: include file not found) while `build.py` exited 0, and 7 of 11 unit tests failed. Re-rendering the page fixed it (11 of 11), and the clean full build above has no warnings. Warning counts must strip ANSI colour codes first.

`validate_questions.py`: 243 questions, 0 errors, 0 warnings. `terminology.py`: exit 0. `paraphrase_check.py ts-4.4` (main tree): exit 0. Total in the passing runs: 690 + 26 + 283 = **999**. There is still no human validation.

## Run 2026-12-04 — TS 4.3 closure (main tree)

**Passed:** page render of `01-schema-contracts.qmd`, 0 warnings; `pytest` on bilingual parity, terminology, privacy and TS 4.3 code, 28; `terminology.py` exit 0. **Not executed:** clean build and full suites (wording and records only; covered by the next stable-snapshot run). The intermittent language-switcher failure is recorded in the entry below and has not recurred in a later run of that suite, because none was made.

## Run 2026-12-04 — TS 4.3 (isolated temporary worktree: (development commit) + all uncommitted TS 4.3 files)

| Suite | Command | Passed | Failed | Not executed | Blocked |
|---|---|---|---|---|---|
| Clean full build | `python3 scripts/build.py` | ✓ 0 warnings | 0 | — | — |
| Python | `pytest` (project `.venv`) | **668** | 0 | 0 | 0 |
| JavaScript | `npm run test:js` | **26** | 0 | 0 | 0 |
| End-to-end, run 1 | `npm run test:e2e` | 271 | **1** | 0 | 0 |
| End-to-end, run 2 (same snapshot) | `npm run test:e2e` | **272** | 0 | 0 | 0 |

The run 1 failure was `site.spec.js` "switcher keeps the page and the section anchor": a 10 s wait for the page-ready flag expired with 8 workers. The same test then passed 8 of 8 repeats, and the whole suite passed. It is recorded as an **intermittent timeout**; its cause was not investigated and nothing was changed for it.

`validate_questions.py`: 231 questions, 0 errors, 0 warnings. `terminology.py`: exit 0. `paraphrase_check.py ts-4.3` (main tree): exit 0. Total in the passing runs: 668 + 26 + 272 = **966**. There is still no human validation.

## Run 2026-12-04 — TS 4.2 correction (isolated worktree: (development commit) + the correction)

| Check | Result |
|---|---|
| `validate_questions.py` | **Passed**: 219 questions, 0 errors, 0 warnings |
| `terminology.py` | **Passed** |
| `pytest` on data, units, TS 4.2 code, terminology, bilingual parity and privacy | **Passed** 186; 1 skipped (`_site` privacy scan, no build) |
| Clean build, full pytest, JS, Playwright | **Not executed** for this question-only change; they belong to the next full snapshot validation (TS 4.3) |

## Run 2026-12-01 — TS 4.2 (isolated worktree: (development commit) + all uncommitted TS 4.2 work)

| Suite | Command | Passed | Failed | Not executed | Blocked |
|---|---|---|---|---|---|
| Clean full build | `python3 scripts/build.py` | ✓ 0 warnings | 0 | — | — |
| Python | `uv run pytest` | **646** | 0 | 0 | 0 |
| JavaScript | `npm run test:js` | **26** | 0 | 0 | 0 |
| End-to-end | `npm run test:e2e` | **261** | 0 | 0 | 0 |

Notes: a temporary worktree, created from (development commit) and populated with every uncommitted TS 4.2 file; logs kept outside the repository. `validate_questions.py`: 219 questions, 0 errors, 0 warnings. `paraphrase_check.py ts-4.2` (main tree, which has `_private/guide_text.txt`): maximum similarity 0.29; `terminology.py`: exit 0. The 50 new Python tests are the TS 4.2 code suite plus the unit, parity, data and terminology checks. Totals: 646 + 26 + 261 = **933**. Review evidence is separate: see `reviews/ts-4.2.md` and `QUESTION_REVIEW.md`; there is still no human validation.

## Run 2026-11-30 — TS 4.1 (isolated worktree: HEAD + TS 4.1, Domain 4 index and the Domain 1–3 index layout fix)

| Suite | Command | Passed | Failed | Not executed | Blocked |
|---|---|---|---|---|---|
| Clean full build | `python3 scripts/build.py` | ✓ 0 warnings | 0 | — | — |
| Python | `uv run pytest` | **596** | 0 | 0 | 0 |
| JavaScript | `npm run test:js` | **26** | 0 | 0 | 0 |
| End-to-end | `npm run test:e2e` | **250** | 0 | 0 | 0 |

Notes: `validate_questions.py`: 207 questions, 0 errors, 0 warnings. The Domain 1–3 index tables were checked at 375 px with a throwaway Playwright script (0 px overflow); no suite covered those pages at that width before.

## Run 2026-11-29 — Domain 3 closure (main tree, no concurrent writers)

| Suite | Command | Passed | Failed | Not executed | Blocked |
|---|---|---|---|---|---|
| Clean full build | `python3 scripts/build.py` | ✓ 0 warnings | 0 | — | — |
| Python | `uv run pytest` | **563** | 0 | 0 | 0 |
| JavaScript | `npm run test:js` | **26** | 0 | 0 | 0 |
| End-to-end | `npm run test:e2e` | **238** of 239 | **1** | 0 | 0 |
| End-to-end re-run after the fix | `tests/e2e/unit36.spec.js` | **10** | 0 | 0 | 0 |

Notes: the full e2e run **failed** `unit36.spec.js › no horizontal overflow at 375px` on the ES TS 3.6 index: the prerequisites pill lengthened by the audit fix did not wrap. The pill was shortened in EN and ES, the page was re-rendered and the unit's spec re-run (10/10). The full build on the main tree (`/mnt/c`) took about 80 minutes against 2–3 minutes in `/tmp` worktrees; later full runs use worktrees.

## Run 2026-11-29 — TS 3.6 (isolated worktree: HEAD + TS 3.6)

| Suite | Command | Passed | Failed | Not executed | Blocked |
|---|---|---|---|---|---|
| Clean full build | `python3 scripts/build.py` | ✓ 0 warnings | 0 | — | — |
| Python | `uv run pytest` | **563** | 0 | 0 | 0 |
| JavaScript | `npm run test:js` | **26** | 0 | 0 | 0 |
| End-to-end | `npm run test:e2e` | **239** | 0 | 0 | 0 |

Notes: `validate_questions.py`: 195 questions, 0 errors, 0 warnings. This run also covers the TS 3.4 S4 fix ((development commit)), whose full suites had been deferred.

## Run 2026-11-29 — TS 3.5 (isolated worktree: HEAD + TS 3.5)

| Suite | Command | Passed | Failed | Not executed | Blocked |
|---|---|---|---|---|---|
| Clean full build | `python3 scripts/build.py` | ✓ 0 warnings | 0 | — | — |
| Python | `uv run pytest` | **521** | 0 | 0 | 0 |
| JavaScript | `npm run test:js` | **26** | 0 | 0 | 0 |
| End-to-end | `npm run test:e2e` | **229** | 0 | 0 | 0 |

Notes: `validate_questions.py`: 183 questions, 0 errors, 0 warnings.

## Run 2026-11-29 — TS 3.4 S4 fix (main tree, targeted)

| Suite | Command | Passed | Failed | Not executed | Blocked |
|---|---|---|---|---|---|
| Python, targeted | `uv run pytest tests/unit/test_units.py tests/unit/test_data.py tests/unit/test_bilingual_parity.py tests/unit/test_ts11_unit.py` | **130** | 0 | 0 | 0 |
| Clean build, full suites | — | — | — | **Not executed** (deferred to the Domain 3 closure run) | — |

Notes: the first targeted run **failed** `test_every_ks_item_is_taught_practised_and_assessed[ts-3.4]` because the new S4 had no question; q-0172 was tagged `s4`. `validate_questions.py`: 171 questions, 0 errors, 0 warnings.

## Run 2026-11-29 — TS 3.4 (isolated worktree: HEAD + TS 3.4)

| Suite | Command | Passed | Failed | Not executed | Blocked |
|---|---|---|---|---|---|
| Clean full build | `python3 scripts/build.py` | ✓ 0 warnings | 0 | — | — |
| Python | `uv run pytest` | **486** | 0 | 0 | 0 |
| JavaScript | `npm run test:js` | **26** | 0 | 0 | 0 |
| End-to-end | `npm run test:e2e` | **219** | 0 | 0 | 0 |

Notes: the builder handed back before finishing its own unit-scoped run after the fix cycle; this isolated run covers it. `validate_questions.py`: 171 questions, 0 errors, 0 warnings.

## Run 2026-11-29 — TS 3.3 (isolated worktree: HEAD + TS 3.3)

| Suite | Command | Passed | Failed | Not executed | Blocked |
|---|---|---|---|---|---|
| Clean full build | `python3 scripts/build.py` | ✓ 0 warnings | 0 | — | — |
| Python | `uv run pytest` | **444** | 0 | 0 | 0 |
| JavaScript | `npm run test:js` | **26** | 0 | 0 | 0 |
| End-to-end | `npm run test:e2e` | **209** | 0 | 0 | 0 |

Notes: a first attempt was **discarded as contaminated**: two runs started in the same worktree (a background launch had started unnoticed), so Quarto failed to move a page and the build log, written inside the worktree, held absolute paths that `test_privacy.py` flagged, and the overlapping e2e run failed 71 tests. The stray run was left to finish, the log was moved outside the worktree, and the suites were run once more; the results above are from that single clean run. `validate_questions.py`: 159 questions, 0 errors, 0 warnings.

## Run 2026-11-29 — TS 3.2 (isolated worktree: HEAD + TS 3.2)

| Suite | Command | Passed | Failed | Not executed | Blocked |
|---|---|---|---|---|---|
| Clean full build | `python3 scripts/build.py` | ✓ 0 warnings | 0 | — | — |
| Python | `uv run pytest` | **389** | 0 | 0 | 0 |
| JavaScript | `npm run test:js` | **26** | 0 | 0 | 0 |
| End-to-end | `npm run test:e2e` | **199** | 0 | 0 | 0 |

Notes: `validate_questions.py` gave 148 questions, 0 errors, 0 warnings. The builder's unit-scoped run had flagged an email-like string in this report (added after the TS 3.1 run, so it was in commit (development commit)); it was reworded before this run.

## Run 2026-11-29 — TS 3.1 (isolated worktree: HEAD + TS 3.1 and the Domain 3 index)

| Suite | Command | Passed | Failed | Not executed | Blocked |
|---|---|---|---|---|---|
| Clean full build | `python3 scripts/build.py` | ✓ 0 warnings | 0 | — | — |
| Python | `uv run pytest` | **361** | 0 | 0 | 0 |
| JavaScript | `npm run test:js` | **26** | 0 | 0 | 0 |
| End-to-end | `npm run test:e2e` | **189** | 0 | 0 | 0 |

Notes: `validate_questions.py` gave 137 questions, 0 errors, 0 warnings after scope confirmation by agents. The builder's first unit-scoped run failed `test_privacy.py` on a fixture string (a newline followed by an `@` import of a short file name) that matched the email pattern; it was rewritten before review.

## Run 2026-11-29 — Domain 2 closure (main tree, no concurrent writers)

| Suite | Command | Passed | Failed | Not executed | Blocked |
|---|---|---|---|---|---|
| Clean full build | `python3 scripts/build.py` | ✓ 0 warnings | 0 | — | — |
| Python | `uv run pytest` | **337** | 0 | 0 | 0 |
| JavaScript | `npm run test:js` | **26** | 0 | 0 | 0 |
| End-to-end | `npm run test:e2e` | **179** | 0 | 0 | 0 |

## Run 2026-11-29 — TS 2.5 (isolated worktree: HEAD + TS 2.5)

| Suite | Command | Passed | Failed | Not executed | Blocked |
|---|---|---|---|---|---|
| Clean full build | `python3 scripts/build.py` | ✓ 0 warnings | 0 | — | — |
| Python | `uv run pytest` | **337** | 0 | 0 | 0 |
| JavaScript | `npm run test:js` | **26** | 0 | 0 | 0 |
| End-to-end | `npm run test:e2e` | **179** | 0 | 0 | 0 |

Notes: `validate_questions.py` gave 126 questions, 0 errors, 0 warnings after scope confirmation by agents.

## Run 2026-11-28 — TS 2.4 (isolated worktree: HEAD + TS 2.4)

| Suite | Command | Passed | Failed | Not executed | Blocked |
|---|---|---|---|---|---|
| Clean full build | `python3 scripts/build.py` | ✓ 0 warnings | 0 | — | — |
| Python | `uv run pytest` | **318** | 0 | 0 | 0 |
| JavaScript | `npm run test:js` | **26** | 0 | 0 | 0 |
| End-to-end | `npm run test:e2e` | **169** | 0 | 0 | 0 |

Notes: `validate_questions.py` gave 115 questions, 0 errors, 0 warnings after scope confirmation by agents.

## Run 2026-11-28 — TS 2.3 (isolated worktree: HEAD + TS 2.3 and its cross-links)

| Suite | Command | Passed | Failed | Not executed | Blocked |
|---|---|---|---|---|---|
| Clean full build | `python3 scripts/build.py` | ✓ 0 warnings | 0 | — | — |
| Python | `uv run pytest` | **298** after the fix (297 + 1) | 0 | 0 | 0 |
| JavaScript | `npm run test:js` | **26** | 0 | 0 | 0 |
| End-to-end | `npm run test:e2e` | **157** | 0 | 0 | 0 |

Notes:
- The first run **failed** `test_privacy.py`: an example URL with embedded credentials (a password before the `@` of the host) matched the email pattern. It became `user:***@docs.example.com`, which is still rejected by `load_document` for embedded credentials.
- After the fix: re-rendered pages; privacy, TS 2.3 code and integration tests gave 34 passed; `unit23.spec.js` gave 12/12.

## Run 2026-11-28 — TS 2.2 (isolated worktree: HEAD + TS 2.2, TS 2.3 excluded)

| Suite | Command | Passed | Failed | Not executed | Blocked |
|---|---|---|---|---|---|
| Clean full build | `python3 scripts/build.py` | ✓ 0 warnings | 0 | — | — |
| Python | `uv run pytest` | **269** after the fix (268 + 1) | 0 | 0 | 0 |
| JavaScript | `npm run test:js` | **26** | 0 | 0 | 0 |
| End-to-end | `npm run test:e2e` | **145** | 0 | 0 | 0 |

Notes:
- The first run **failed** `test_privacy.py`: a fictional email address appeared in a TS 2.2 exercise. It was replaced by an internal queue name in EN and ES, together with the matching solution text.
- After the fix: `test_privacy.py` plus integration gave 11 passed, and `unit22.spec.js` gave 12/12 after the page was re-rendered.

## Run 2026-11-28 — TS 2.1 (isolated worktree: HEAD + TS 2.1 only)

| Suite | Command | Passed | Failed | Not executed | Blocked |
|---|---|---|---|---|---|
| Clean full build | `python3 scripts/build.py` | ✓ 0 warnings | 0 | — | — |
| Python | `uv run pytest tests/unit` + `tests/integration` | **245** (238 + 7) | 0 | 0 | 0 |
| JavaScript | `npm run test:js` | **26** | 0 | 0 | 0 |
| End-to-end | `npm run test:e2e` | **133** | 0 | 0 | 0 |

Notes:
- A first isolated pytest run **failed** `test_glossary_anchors_resolve`: the TS 2.1/2.2 glossary terms had no term flashcards. 11 term-only cards were added.
- The next e2e run **failed** 1 test. Its expected flashcard count (7) did not include the 5 term cards. The count was corrected to 12, and `unit21.spec.js` then gave 12/12 (full suite: 133 passed).

## Run 2026-11-28 — Domain 1 closure (isolated worktree)

Run in a temporary git worktree created from (development commit) plus only the Domain 1 closure changes, starting with no `*/_generated/` and no `_site/`. This isolates it from the TS 2.1 work in progress.

| Suite | Command | Passed | Failed | Not executed | Blocked |
|---|---|---|---|---|---|
| Clean full build | `python3 scripts/build.py` | ✓ 0 Quarto warnings or errors (after the `prepare()` fix) | 0 | — | — |
| Python | `uv run pytest` | **229** | 0 | 0 | 0 |
| JavaScript | `npm run test:js` | **26** | 0 | 0 | 0 |
| End-to-end (Chromium) | `npm run test:e2e` | **121** | 0 | 0 | 0 |

Notes:
- **First isolated build: Failed.** Quarto resolves includes before its pre-render hook, so a fresh checkout without `en/_generated/` stopped with "Include directive failed". Fixed in `scripts/build.py` (`prepare()`), then rebuilt from a fresh state: Passed.
- **Earlier run in the main working tree: discarded as evidence.** It ran while the TS 2.1 builder agent was writing files, and the results (3 pytest failures, incomplete e2e) reflected that unfinished work, not Domain 1.

## Run 2026-11-25 — Gate 2 closure (after independent re-scoring)

| Suite | Command | Passed | Failed | Not executed | Blocked |
|---|---|---|---|---|---|
| Clean full build | `python3 scripts/build.py` | ✓ 0 Quarto warnings or errors | 0 | — | — |
| Python | `uv run pytest tests` | **100** | 0 | 0 | 0 |
| JavaScript | `npm run test:js` | **26** | 0 | 0 | 0 |
| End-to-end (Chromium, Pages subpath, axe, 5 widths) | `npm run test:e2e` | **49** | 0 | 0 | 0 |
| Question validator | `scripts/validate_questions.py` | 14 questions, 0 errors, 0 warnings; 11 exam-core and simulator-eligible, 3 complementary | — | — | — |
| Live API runs | — | — | — | **Not executed** (no authorisation) | — |

New since the Gate 2 report:
- tests for scope and simulator eligibility, including that complementary or unchecked items never reach the official pool;
- the four learning dimensions and mastery;
- the input-token budget and the cap on consecutive tool failures;
- truncation evidence kept in the trace;
- a check that the example outputs are real runs, without needing a built site;
- an e2e test for exercises, competence and mastery.

Defect found and fixed during this run: the exercise-status blocks had been inserted inside the solution callouts, breaking the callout structure. They were moved after each callout; the parity and integration tests caught it.

## Run 2026-11-25 — end of the TS 1.1 pilot (Gate 2)

Environment as in Gate 1, plus `anthropic==2.14.0` in the project `.venv` (Python 3.12, uv group `live`), used **only offline** to validate response shapes. No API call was made.

| Suite | Command | Passed | Failed | Not executed | Blocked |
|---|---|---|---|---|---|
| Build (both languages, clean) | `python3 scripts/build.py` | ✓: 17 pages per language, 0 Quarto warnings or errors | 0 | — | — |
| Python unit + integration | `uv run pytest tests` | **94** | 0 | 0 | 0 |
| JavaScript unit | `npm run test:js` | **21** | 0 | 0 | 0 |
| End-to-end (Chromium, served under `/claude-certification-hub/`) | `npm run test:e2e` | **48** | 0 | 0 | 0 |
| Question validator (structural) | `python3 scripts/validate_questions.py` | 14 questions, 0 errors, 0 warnings | — | — | — |
| Example reproducibility | each example run twice, outputs hashed | 5/5 identical | 0 | — | — |
| Mermaid rendering (browser) | count `svg#mermaid-*`, look for "Syntax error" | EN 4/4, ES 4/4, 0 errors | 0 | — | — |
| Visual matrix | `node tests/e2e/screenshots.mjs --set unit` | 120 screenshots (6 pages × EN/ES × light/dark × 5 widths), sample reviewed | — | — | — |
| **Live API runs** (`--live`) | — | — | — | **Not executed** (billed calls; no authorisation) | — |
| GitHub Actions | — | — | — | **Not executed** (no remote) | — |
| Firefox / WebKit | — | — | — | **Not executed** (Chromium only) | — |

### What the mock-mode tests do and do not prove

They prove that the loop code handles the documented response shapes and the main tool-use contract rules correctly and deterministically, and that every scripted response validates against the real SDK types (`anthropic.types.Message`, `StopReason`, `ToolResultBlockParam`). They do **not** prove how a real model behaves (its wording, tool choices or timing), because the model's decisions are scripted. No result in this report comes from the real API.

### New TS 1.1 coverage (in addition to all Gate 1 tests, which still pass)

| Area | Tests |
|---|---|
| Code (`test_ts11_code.py`, 30) | SDK version; every scripted response validates as `anthropic.types.Message`; `tool_result` keys ⊆ SDK param type; tool schemas; contract rules (missing, unknown or duplicate results, results first, orphan results, empty content, merging of consecutive turns); behaviour of examples 1–5; `max_tokens` retry only for a truncated `tool_use`, with a ceiling; truncated text; terminal stop reasons; budget, wall-clock and tool-timeout safeguards (including a timing test showing that hung tools no longer block); anti-pattern comparison; determinism |
| Unit (`test_ts11_unit.py`, 12) | Schemas (unit, questions, glossary, flashcards); validator clean; question source ⇔ JSON in sync; identical section IDs EN/ES; every K/S item has teaching sections in both languages, examples, exercises and questions; the traceability table lists every item and all 14 questions; glossary anchors resolve; scenario flashcards; measurable objectives; rendered diagrams, code filenames and real outputs |
| JS (`learning.test.js`, 5) | Exact-set grading (single and multiple); seeded shuffle; Leitner scheduling; unit completion across languages |
| E2E (`unit.spec.js`, 18) | Mermaid renders (EN/ES); language switch keeps subpage and anchor; practice: feedback, per-distractor explanations, persistence, cross-language history, exact selection count, retry; bilingual mode; flashcard scheduling; glossary search in both languages; sections and objectives complete the unit, and the hub shows 1/30 in the other language; axe (WCAG 2.2 A/AA, no serious or critical) on 6 unit pages × EN/ES × light/dark; no horizontal overflow at 375/768/1024/1440/1920 |

### Defects found and fixed in Phase 2

| Source | Defect | Fix |
|---|---|---|
| Agent technical review | Wrong claim that split user messages cause HTTP 400; mock too strict | Text corrected; mock merges consecutive turns (test added) |
| Agent technical review | Example 4 tool timeout did not bound wall-clock time | Shared deadline plus non-blocking shutdown (timing test added) |
| Agent technical review | Truncation demo did not match the documented case | Mock returns an incomplete `tool_use`; Example 3 branches on the last block |
| Agent reviews | 28 further technical, pedagogical and bilingual findings (see `reviews/ts-1.1.md`) | All addressed, then verified by a third agent |
| Validator | Answer-length cues in 3 questions | Distractors rebalanced; stricter cue checks |
| axe (e2e) | Breadcrumb contrast; callout headers with `aria-expanded` but no role; breadcrumb target size; dark-mode contrast of Mermaid labels, syntax highlighting and inline code | Token-based CSS fixes; button semantics and keyboard support for callout headers; `a11y` highlight themes |
| e2e | Horizontal overflow at 375 px (long inline code, scenario pills) | Wrapping rules |
| Build | Preview server crashed when a request arrived during a rebuild | `serve.py` serves a fallback 404 |

### Known limitations

- Live mode is untested by design.
- Chromium only.
- Native date inputs follow the browser locale.
- A clean build takes about 5.5 minutes on the Windows-mounted filesystem.
- Abandoned tool threads in Example 4 finish in the background (documented in its docstring).

## Run 2026-11-25 — end of Phases 0–1 (Gate 1)

Environment: WSL2 Linux, Quarto 1.9.38, Python 3.14.4 (`.venv` via uv), Node 24.19.0, @playwright/test 1.59.1 using a cached Chromium headless shell (no download), @axe-core/playwright 4.10.2.

| Suite | Command | Result |
|---|---|---|
| Build (both languages) | `python3 scripts/build.py` | **Passed**: 10 pages per language, 0 Quarto warnings |
| Python unit + integration | `uv run pytest` | **Passed**: 50/50 |
| JavaScript unit | `npm run test:js` | **Passed**: 16/16 |
| End-to-end (served under `/claude-certification-hub/`) | `npm run test:e2e` | **Passed**: 30/30 |
| Visual matrix | `npm run screenshots` | **Generated**: 80 screenshots (4 pages × EN/ES × light/dark × 375/768/1024/1440/1920), reviewed in part by the developer; pending author approval |
| GitHub Actions (`validate.yml`, `publish.yml`) | — | **Not executed** (no remote; YAML parses) |

### Coverage of the requested bilingual validations

| Requirement | Evidence | Status |
|---|---|---|
| Equivalent pages exist in both trees | `test_bilingual_parity::test_same_page_set`, `test_site::test_page_map_matches_both_trees`, e2e "every page has an equivalent" (6 pages) | Passed |
| Canonical identifiers match | Section IDs (source and rendered), components, includes, links: `test_anchor_ids_components_includes_and_links_match`, `test_rendered_section_ids_match` | Passed |
| No untranslated interface strings | `test_i18n_dictionaries_have_identical_keys_and_are_translated`, `test_i18n_keys_used_in_js_exist`, navbar label check, Spanish-language heuristic per page | Passed |
| Learning objectives equivalent | TS titles generated from a single source (`blueprint.json`) for both trees | Passed (structure); units not yet written |
| Question IDs and answers match | — | Not executed (question bank is Phase 4) |
| Internal links valid | `test_internal_links_resolve`, `test_no_root_absolute_urls` | Passed |
| Language switching works | JS unit tests (subpath, localhost, fallback, anchor) and e2e (page + anchor kept, preference persists, root redirect) | Passed |
| Progress persists across languages | Store unit test; e2e: hub status and date EN→ES, unit completed ES→EN | Passed |
| Active exams survive language changes | — | Not executed (simulator is Phase 4) |
| Both trees render | Build | Passed |
| GitHub Pages subpath compatibility | e2e served under `/claude-certification-hub/`; 404 page; no root-absolute URLs | Passed |
| Separate search indexes, no mixed results | `test_html_lang_and_separate_search_index`; e2e search EN ("blueprint") and ES ("escenarios") | Passed |
| Correct `<html lang>` | `test_html_lang_and_separate_search_index` | Passed |

### Other checks

| Check | Evidence | Status |
|---|---|---|
| Data schemas (registry, blueprint, coverage, progress) | `test_data.py` | Passed |
| Blueprint fidelity to guide v1.1 (60/120/4-of-6/720, weights, 7-5-6-6-6 TS) | `test_blueprint_matches_guide` | Passed |
| Coverage report up to date | `test_coverage_report_is_current` | Passed |
| Export / reset / import round trip; invalid score rejected; corrupted storage backed up | e2e + store unit tests | Passed |
| Responsive: no horizontal overflow, switcher visible at 375/768/1024/1440/1920 on 6 pages × 2 languages | e2e | Passed |
| Accessibility: no serious or critical axe violations (WCAG 2.0/2.1/2.2 A/AA) on 6 pages × EN/ES × light/dark | e2e | Passed, after fixing 2 findings (page-navigation contrast, unlabelled file input) |
| Token contrast (WCAG AA) in both schemes | `test_design_tokens.py` | Passed |
| Dark mode persists across languages | e2e | Passed |
| Navbar marks exactly one correct active item | e2e (4 pages) | Passed, after fixing Quarto's sidebar-based highlighting |
| Privacy: `.gitignore` rules, no PDF or `_private` tracked, no secrets, personal paths or emails in tracked files or `_site/` | `test_privacy.py` | Passed |

### Defects found and fixed during this phase

1. Quarto warned about an `output-dir` outside the project. Fixed: each project renders to its own `_site`, and the build assembles the result.
2. Exam facts were rendered as a bullet list, the certification description was oversized, and the title was truncated on phones. Fixed in CSS.
3. axe: insufficient contrast in Quarto previous/next navigation, and an unlabelled hidden file input. Fixed.
4. The navbar highlighted "Study Plan" on every CCAR-F page. Fixed in `main.js`, with an e2e test.
5. The guide month showed in English on the Spanish card. Fixed with locale formatting (`formatMonth`).

### Known limitations

- Native date inputs show the browser's locale format: `mm/dd/yyyy` in the en-US test browser, regardless of page language.
- Screenshots and e2e ran in Chromium only. Firefox and WebKit are not executed.

### TS 5.3, revisión (segunda ejecución nativa)
- Build: 0 advertencias. pytest: 807 pasaron, 1 falló (`test_ts11_unit::test_question_bank_passes_structural_validation`, esperado: 13 avisos de alcance sin confirmar). JS 26 pasaron. e2e 342 pasaron. Sin revisión humana.
