# Independent review — TS 1.1 pilot unit

All reviewers are **AI agents** that did not author the content, each started without the author's context. **No human review has taken place yet**; the author's academic review is Gate 2. Reviews followed `_docs/REVIEW_RUBRIC.md`.

| Round | Reviewer | Scope | Date |
|---|---|---|---|
| 1a | Technical agent (independent) | Pages (EN), code, 12 questions; checked against current official docs and ran the examples | 2026-11-25 |
| 1b | Pedagogical and bilingual agent (independent) | Pages EN+ES, 12 questions, objectives, glossary, UI strings | 2026-11-25 |
| 2 | Verification agent (independent, new) | Checks every round-1 finding; technical, pedagogical and bilingual review of the 14 revised questions | 2026-11-25 (see below) |

## Round 1 scores (before fixes)

| Technical | A1 | A2 | A3 | A4 | A5 | A6 | A7 |
|---|---|---|---|---|---|---|---|
| Score | 2 | 3 | 2 | 3 | 3 | 2 | 2 |

| Pedagogical / bilingual | B1 | B2 | B3 | B4 | B5 | B6 | B7 |
|---|---|---|---|---|---|---|---|
| Score | 3 | 2 | 2 | 2 | 3 | 3 | 2 |

By the rubric's acceptance rule (no criterion below 2, technical average ≥ 2.5), round 1 was **borderline**: the technical average was 2.43. All findings below were addressed before round 2.

## Round 1 findings and actions

### Technical (1a)

| # | Severity | Finding | Action |
|---|---|---|---|
| T1 | Major | Pages, mock and q-0008 claimed that split or consecutive user messages cause HTTP 400 because "roles must alternate". The API merges consecutive same-role turns; the documented harm is fewer parallel calls. | Corrected in 02 (rule 4, contract note, self-check 2), 04 (common-errors table) and q-0008(b). The mock now merges consecutive turns before validating, and a test covers it. |
| T2 | Major | `ex4._run_tools` per-tool timeout did not bound wall-clock time (`with ThreadPoolExecutor` waited for hung tools). | One shared deadline, `shutdown(wait=False, cancel_futures=True)`; a new test asserts that two hung tools under a 0.2 s deadline return in < 1 s. The docstring explains that threads cannot be killed and that side-effect tools need their own timeouts. |
| T3 | Major | Practice Basic 1 inferred `stop_reason` from content, the anti-pattern being taught. | The log now shows `stop=` per call; the solution acts on it and warns that text-only responses can be `max_tokens` or `refusal`. |
| T4 | Minor | The mock's truncated response was text, while the page called it the remedy for a truncated `tool_use`. | The mock returns an incomplete `tool_use` for tool turns and cut text otherwise; ex3 retries only when the last block is `tool_use` and returns truncated text marked as such; the table and tests are updated. |
| T5 | Minor | Missing nuance for `refusal` and `model_context_window_exceeded`. | Rows reworded to match the docs (`stop_details` and fallback; response valid but truncated at the context limit). |
| T6 | Minor | The tool runner was framed as a side option; the docs make it the default. | Rewritten in 03 and 04 (default recommendation, beta, manual loop for custom control, `max_iterations` as a safeguard); X-09 updated. |
| T7 | Minor | It was not stated that thinking is on by default and can appear on any turn. | Added to 02 (history). |
| T8 | Minor | The mock missed some invalid requests. | Added checks: results without a preceding `tool_use`, duplicate results, empty content; claim toned down to "teaching subset". |
| T9 | Minor | "trips at the fourth call" was inaccurate. | Now "after four model calls … before a fifth". |
| T10 | Minor | K2 was mapped to a question that tests `is_error`. | Added q-0013 (history handling, K2/S2) and remapped q-0009 to S2. Also added q-0014 (hybrid design, K3), closing the reviewer's K3 gap. |
| T11 | Minor | Weak distractors in q-0004(c) and q-0002(b); contrived detail in the q-0002 stem. | Replaced with near-misses; the stem was simplified. |

### Pedagogical and bilingual (1b)

| # | Severity | Finding | Action |
|---|---|---|---|
| P1 | Major | Answer-length cue: the key was the longest option in 10 of 12 questions. | All options rebalanced. The validator now warns if a key is > 8 % longer than every distractor (EN and ES) and if the key is the longest in > 50 % of questions. |
| P2 | Major | All multi-select keys were a+c. | Keys are now b+e (q-0003), a+d (q-0006) and c+d (q-0012). The validator checks for a uniform key. |
| P3 | Major | Strawman distractors (q-0006, q-0010, q-0012). | Replaced with near-misses: tolerant marker matching, a larger cap, a stop_sequence; executing truncated input that still parses; keeping the last N messages; retrying the 400. |
| P4 | Minor | Red herring in the q-0002 stem. | Removed. |
| P5 | Major | Advanced 2 hypothesis 1 and a common-errors row contradicted the 400 rule. | Both corrected (history rebuilt each iteration; unpaired results would 400). |
| P6 | Major | Promised self-checks were missing on pages 03 and 04. | Added "Check your understanding" to both, plus predict-the-output prompts on 03 (EN and ES). |
| P7 | Minor | Intermediate 1 and Advanced 1 solutions were only outlines. | Reference snippets added. |
| P8 | Minor | The Basic 2 solution lacked a branch for other stop reasons. | Added an explicit `raise` and the reason for it. |
| P9 | Minor | The loop C demo invited "just raise the cap". | One explanatory sentence added; q-0006(c) tests the same misconception. |
| P10 | Minor | The approval gate was listed as an operational safeguard limit. | Moved out of the limits table and presented as a related control (TS 1.4/1.5). |
| P11 | Major | q-0003 Spanish explanation mistranslated. | Corrected. |
| P12–14 | Minor | Spanish terminology drift and unnatural phrasing; untranslated "trade-off" and "harness"; English-only subtitle. | All listed corrections applied (desbocada, límite/tope, log de auditoría, catálogo, control de aprobación, glosses, subtitle, phrasing fixes). |
| P15 | Minor | Mixed Spanish regional variants. | Latin American Spanish adopted (es-CO number and date formats); "Ingresa un número entero…". |
| P16 | Minor | Complementary content was not labelled (q-0010; the seven `stop_reason` values in the checklist). | Labelled in the traceability table (†) and in the mastery checklist. |
| P17 | Minor | Flashcards tested recall only. | Four scenario cards added (16 cards in total); schema and component extended. |

## Round 2 — verification (independent agent, 2026-11-25)

**Part A, fixes:** 22 of 23 round-1 findings verified FIXED. T1 was PARTIAL: two leftover "role alternation" phrases on pages 03 and 04 (EN and ES), now corrected. T2 was verified empirically: two hung tools under a 0.3 s deadline returned in 0.301 s.

**Part B, questions (14):**

| Axis | Result |
|---|---|
| Technical | 13 PASS; **q-0013 FAIL**: the stem described the wrong symptom (`content[0].text` raises an AttributeError when there is no preamble). The stem was corrected as the reviewer specified, and a re-check returned PASS. |
| Pedagogical | 14 PASS |
| Bilingual | 14 PASS; q-0010 "importe" changed to "monto" (regional consistency) and re-checked PASS |

**New problems reported and fixed:** the 05-practice description said 12 questions; thinking-by-default was stated too broadly (now limited to Opus 5.5 and Haiku 5.5); empty text blocks passed the mock's empty-content check; the refusal row wording in the Example 3 table.

**Optional suggestions not applied:** rephrasing q-0006(e) and the q-0012 stem. Both questions passed every axis, and changing them would invalidate that review.

**Accessibility findings during final testing (automated, axe-core):** dark-mode contrast of Mermaid edge labels (a fixed light-grey background from Mermaid), inline code inside table headers, callout titles and question options, code-filename headers, plain-text log blocks, and a non-wrapping log block that created an unfocusable scroll region. All were fixed in `site.css` with the design tokens. Inline code now has a token-based style, and its contrast pair was added to `test_design_tokens.py`.

## Status after review

- **Questions:** all 14 are `quality-assured`. The review trail is per question in `questions.json` (`review_log`), with reviewer type `automated` or `agent`. **None are `human-approved`.**
- **Unit:** `pedagogically-reviewed` in the coverage matrix. The round-1 rubric scores are recorded; no re-scoring was performed after the fixes, so the scores above describe the version before the fixes.
- **Next:** the author's academic review (Gate 2).

## Re-scoring for Gate 2 (independent agents, 2026-11-25)

The author required a complete re-application of the rubric to the final version, without changing criteria or thresholds. Each re-scoring was done by a **fresh** agent that had not taken part in writing or reviewing the unit, with the earlier scores withheld to avoid anchoring. **No human has scored the unit yet.**

| Criterion | Round 1 (before fixes) | Re-score 1 — commit (development commit) | Re-score 2 — commit (development commit) |
|---|---|---|---|
| A1 Accuracy | 2 | 3 | 3 |
| A2 Traceability | 3 | 2 | 3 |
| A3 Implementation | 2 | 3 | 3 |
| A4 Architectural reasoning | 3 | 3 | 3 |
| A5 Trade-offs | 3 | 3 | 3 |
| A6 Failure & debugging | 2 | 3 | 3 |
| A7 Scope discipline | 2 | 2 | 3 |
| **Technical average** | **2.43** (not met) | **2.71** (met) | **3.00** (met) |
| B1 Objective | 3 | 3 | 3 |
| B2 Progression | 2 | 3 | 3 |
| B3 Exercises | 2 | 3 | 3 |
| B4 Assessment alignment | 2 | 3 | 3 |
| B5 Anti-patterns | 3 | 3 | 3 |
| B6 Clarity | 3 | 3 | 3 |
| B7 Bilingual equivalence | 2 | 3 | 3 |
| **Acceptance rule** (all ≥ 2 and A ≥ 2.5) | Not met | **Met** | **Met** |

**Re-score 1 ((development commit)).** No critical or major findings; 7 minor and 6 optional. All 7 minor findings were fixed in (development commit):
- input-token budget;
- cap on consecutive tool failures;
- truncation evidence kept in the trace;
- thinking and Messages API sources;
- scope note on the production page;
- Example 2 wording;
- note on the real-time tool timeout.

The optional items done were: SDK request-timeout note, `pause_turn` comment, live `max_tokens` note, and a site-independent test of real outputs. Not done: replacing distractors in q-0003 and q-0011 (doing so would invalidate the questions' content review).

**Re-score 2 ((development commit)).** All 14 criteria scored 3. No critical or major findings. Five minor findings were fixed after scoring:
- refusal model list moved to "pending re-verification";
- thinking pass-back rule stated as documented;
- the consecutive-turn merge cited inline and in q-0008;
- `DISCREPANCIES.md` lists all three complementary questions;
- the unit test command covers both files.

An independent verification agent checked these post-scoring fixes (see below).

**Other changes after (development commit), covered by re-score 2:**
- condition-scoped discrepancies (step B);
- scope metadata with three complementary questions (step C);
- incremental build modes (step D);
- the four learning dimensions and exercise and competence tracking.

**Verification of the post-scoring fixes** (independent agent; it finished after the table above was drafted):

| Item | Result | Evidence |
|---|---|---|
| Fixes 1–5 | All FIXED | Refusal row: live docs confirm HTTP 200, `stop_details` and fallback; no model named. Thinking rule matches the documented pass-back guidance. Merge claim quoted verbatim from the Messages API reference. `DISCREPANCIES.md` lists q-0008, q-0010 and q-0013. Test command runs both files (47 passed, 1 skipped without a built site). |
| Moved exercise-status blocks | FIXED | All 6 solution callouts are well-formed in EN and ES. |
| Affected criteria | Confirmed 3/3 | A1, A2, A7, B3 and B7 |
| Process note | Corrected | The verifier observed that the acceptance had been recorded in `coverage.json` before its verification completed. The result confirms that record; this section documents the order. |

The refusal model list returned by the latest fetch included the Mythos 5.2/5.1/5 models as well, so it stays "pending re-verification" in `DISCREPANCIES.md` (X-10).
