# Question review log

Review pipeline: `draft` → `structurally-validated` (automated validator) → `technically-reviewed` (independent agent) → `pedagogically-reviewed` (independent agent) → `quality-assured` (bilingual equivalence and answer/distractor verification by an agent, plus automated source traceability) → `human-approved` (author only).

The authoritative per-question trail is the `review_log` field of each question in `shared/data/ccar-f/questions.json`. Every entry records its reviewer type. A `content_hash` ties each review to the exact reviewed text: editing a question resets its status to `draft`.

## Preview originality closure

q-0019, q-0027, q-0051, q-0053, q-0114, q-0188, q-0190 and q-0194 were rewritten and reviewed again by independent agents; all **quality-assured**. **Human-approved: 0.**

## Pre-publication originality closure — 2026-12-05

q-0022, q-0047, q-0048, q-0052, q-0076, q-0109, q-0147, q-0153, q-0156, q-0157, q-0164, q-0177, q-0181 and q-0188 were rewritten or edited and reviewed again by independent agents; all **quality-assured**. **Human-approved: 0.**

## Originality closure (Spanish and translated material) — 2026-12-04

q-0014, q-0020, q-0041, q-0043, q-0077, q-0079, q-0084, q-0094, q-0101, q-0135, q-0136, q-0142, q-0200 and q-0203 were rewritten or edited and reviewed again by independent agents; all **quality-assured**. Eligible: 217 of 243. **Human-approved: 0.**

## Originality remediation — 2026-12-04

q-0009, q-0020, q-0030, q-0033, q-0041, q-0047, q-0069, q-0076, q-0102, q-0164 and q-0178 were edited to remove wording or structure taken from the exam guide. Their earlier review entries were reset and independent agents reviewed them again; all 11 are **quality-assured**. Eligible counts are unchanged (217 of 243). **Human-approved: 0.** Details: `reviews/originality-2026-12.md`.

## Summary — 2026-12-04 (TS 4.4)

q-0236…q-0247: 12 questions, all **quality-assured**, exam-core and simulator-eligible (confirmed by the technical reviewer). Scenarios: sc-5 ×3, sc-6 ×9. Key positions: a = 4, b = 4, c = 2, d = 2.
- **Round 1:** technical 3,0; pedagogical 2,71 (numeric thresholds met; held back by blocking findings, all later resolved).
- **After fixes:** technical 3,0 and pedagogical 3,0; last wording edits confirmed by an agent. Details: `reviews/ts-4.4.md`.
- **Human-approved: 0.**

## Summary — 2026-12-04 (TS 4.3)

q-0224…q-0235: 12 questions, all **quality-assured**, all exam-core and simulator-eligible (scope confirmed by the technical reviewer). Scenarios: sc-1 ×2, sc-6 ×10.
- **Round 1:** technical 2,71; pedagogical 2,43 (not met).
- **After fixes:** technical 3,0; pedagogical 2,86, then 3,0 on final confirmation. Details: `reviews/ts-4.3.md`.
- **Human-approved: 0.**

## Simulator viability risk — SC-6 (recorded 2026-12-04)

After TS 4.5 (2026-12-05; new questions quality-assured by independent agents, no human validation): sc-1 35, sc-2 41, sc-3 30, sc-4 61, sc-5 30, sc-6 31 (228 of 255). Viability is still not demonstrated.

After TS 4.4 (history): sc-1 35, sc-2 41, sc-3 30, sc-4 61, sc-5 26, sc-6 24 (217 of 243). Viability is still not demonstrated.

After TS 4.3 (history): sc-1 35, sc-2 41, sc-3 30, sc-4 61, sc-5 23, sc-6 15 (205 of 231). sc-6 had 5 before TS 4.3 and has 15 now, still the smallest pool, drawn from TS 4.3 and earlier units only. That the 15 four-scenario combinations can each yield 60 items with the approved domain distribution is **not yet demonstrated**. Check it in Phase 4; add questions only where content genuinely belongs.

## Summary — 2026-12-01 (TS 4.2)

q-0212…q-0223: 12 questions, all **quality-assured**. Scenarios: sc-4 ×3 and sc-5 ×9. q-0223 is **complementary** and excluded from the official simulator. Final key positions: a = 3, b = 4, c = 3, d = 2; no key is uniquely the longest in both languages.
- **Round 1:** independent technical and pedagogical/bilingual agents. Technical 2,86 (A1 = 2); pedagogical 2,71 (B4 = 2, B7 = 2). Six blocking defects, all fixed.
- **Cycle 2 re-review:** technical 2,86 (A1 = 2: fit/forecast caveat and the literal reader's 5/10); pedagogical **2,86** (B4 = 2, B7 = 3; the review text reported 2,71 in error) because q-0212, q-0216 and q-0223 recycled unit material.
- **Cycle 2 fixes:** three pages corrected in EN/ES; q-0212, q-0216 and q-0223 rewritten; q-0214 stem and q-0220 difficulty corrected; keys rebalanced.
- **Final targeted confirmation:** technical 3,0 and pedagogical 3,0; no blocking defects. Residual non-blocking fixes (q-0216 distractors, q-0223 K3 tag, q-0212 option c, three one-character key trims, ES nullable wording) were applied and validated structurally.
- **Scope:** 11 exam-core/simulator-eligible and q-0223 complementary, confirmed by the final technical reviewer.

- **Post-confirmation edits (2026-12-04):** an independent agent reviewed them and found one blocking defect (q-0223) and two minor ones (q-0216). Fixed; q-0216 and q-0223 re-confirmed and re-promoted.

**Human-approved: 0.** Details: `reviews/ts-4.2.md`.

## Summary — 2026-11-30 (TS 4.1)

q-0200…q-0211: 12 questions, all **quality-assured**. Scenarios: sc-5 ×11 and sc-4 ×1. q-0210 is **complementary** and excluded from the official simulator. Keys are balanced, three per option position.
- **Round 1:** independent top-model and Sonnet agents.
- **Fix cycle 1:** 10 questions changed (q-0200, q-0202, q-0203, q-0204, q-0206, q-0207, q-0208, q-0209, q-0210, q-0211); q-0209 and q-0210 reordered.
- **Targeted re-review:** the independent top-model agent passed all 10.
- **Scope:** confirmed by agents.

**Human-approved: 0.** Details: `reviews/ts-4.1.md`.

## Summary — 2026-11-29 (TS 3.6)

q-0188…q-0199: 12 questions, all **quality-assured**, all sc-5. q-0195, q-0196 and q-0197 are **complementary** and excluded from the official simulator.
- **Round 1:** independent top-model and Sonnet agents.
- **Fix cycle 1:** 5 questions changed (q-0189, q-0190, q-0191 re-anchored in CI, q-0196 ES, q-0198); ES italics from the `it()` helper changed in the others (lexical).
- **Targeted re-review:** the independent top-model agent passed all 5 and found no change of meaning from the italics.
- **Scope:** confirmed by agents.

**Human-approved: 0.** Details: `reviews/ts-3.6.md`.

## Summary — 2026-11-29 (TS 3.5)

q-0176…q-0187: 12 questions, all **quality-assured**. Scenarios: sc-2 ×9 and sc-4 ×3. q-0185 is **complementary** (docs-backed recovery tools) and excluded from the official simulator.
- **Round 1:** independent top-model and Sonnet agents.
- **Fix cycle 1:** 4 questions changed (q-0176, q-0180, q-0185, q-0186); q-0180 ES then aligned lexically.
- **Targeted re-review:** the independent top-model agent passed all 4.
- **Scope:** confirmed by agents.

**Human-approved: 0.** Details: `reviews/ts-3.5.md`.

## Summary — 2026-11-29 (TS 3.4)

q-0164…q-0175: 12 questions, all **quality-assured**. Scenarios: sc-2 ×8 and sc-4 ×4. q-0171 and q-0175 are **complementary** and excluded from the official simulator.
- **Round 1:** independent top-model and Sonnet agents.
- **Fix cycle 1:** 8 questions changed in content (q-0164, q-0166, q-0167, q-0168, q-0169, q-0170, q-0172, q-0174); q-0165, q-0173 and q-0175 changed only in ES italics (lexical).
- **Targeted re-review:** the independent top-model agent passed the 8 content changes.
- **Scope:** confirmed by agents.
- **Post-commit metadata fix:** q-0172 tagged with the missed skill `s4` (confirmed by the independent top-model agent); q-0174's tag was added and removed. Both reviews re-recorded; content unchanged.

**Human-approved: 0.** Details: `reviews/ts-3.4.md`.

## Summary — 2026-11-29 (TS 3.3)

q-0153…q-0163: 11 questions, all **quality-assured**. Scenarios: sc-2 ×8 and sc-4 ×3. q-0159 and q-0161 are **complementary** and excluded from the official simulator.
- **Round 1:** independent top-model and Sonnet agents.
- **Fix cycle 1:** 5 questions changed (q-0153, q-0158, q-0159, q-0160, q-0161); q-0153 and q-0161 changed again after the targeted re-review.
- **Targeted re-reviews:** the independent top-model agent passed all 5.
- **Scope:** confirmed by agents.

**Human-approved: 0.** Details: `reviews/ts-3.3.md`.

## Summary — 2026-11-29 (TS 3.2)

q-0142…q-0152: 11 questions, all **quality-assured**. Scenarios: sc-2 and sc-4. q-0148, q-0150 and q-0151 are **complementary** and excluded from the official simulator.
- **Round 1:** independent top-model and Sonnet agents.
- **Fix cycle 1:** 6 questions changed (q-0143 ES, q-0144, q-0147 reworded as a scenario, q-0148, q-0150, q-0151 ES).
- **Targeted re-review:** the independent top-model agent passed all 6.
- **Scope:** confirmed by agents.

**Human-approved: 0.** Details: `reviews/ts-3.2.md`.

## Summary — 2026-11-29 (TS 3.1)

q-0131…q-0141: 11 questions, all **quality-assured**. Scenarios: sc-2 and sc-4. q-0133, q-0134 and q-0138 are **complementary** (docs-only rules: path resolution, four hops, on-demand loading) and excluded from the official simulator.
- **Round 1:** independent top-model and Sonnet agents.
- **Fix cycle 1:** 7 questions changed (q-0131, q-0132, q-0134, q-0135, q-0137, q-0139, q-0141); q-0131 and q-0141 retagged to sc-2.
- **Targeted re-review:** the independent top-model agent passed all 7.
- **Scope:** confirmed by agents.

**Human-approved: 0.** Details: `reviews/ts-3.1.md`.

## Summary — 2026-11-29 (TS 2.5)

q-0120…q-0130: 11 questions, all **quality-assured**. Scenarios: sc-2 and sc-4. q-0127 (X-14) and q-0129 (X-15) are **complementary** and excluded from the official simulator.
- **Round 1:** independent top-model and Sonnet agents.
- **Fix cycle 1:** 6 questions changed (q-0122, q-0123 now intermediate, q-0125 ES, q-0127, q-0128 retagged k1–k3, q-0130).
- **Targeted re-review:** the independent top-model agent passed all 6.
- **Scope:** confirmed by agents.

**Human-approved: 0.** Details: `reviews/ts-2.5.md`.

## Summary — 2026-11-28 (TS 2.4)

q-0110…q-0119: 10 questions, all **quality-assured**. Scenarios: sc-2 and sc-4. q-0113 is **complementary** and excluded from the official simulator (headless loading of project servers is docs-only; it cites the guide for the project-scope context and the docs for the behaviour). q-0119 is multi-select.
- **Round 1:** independent top-model and Sonnet agents.
- **Fix cycle 1:** 8 questions changed in academic content or ES wording (q-0110, q-0111, q-0113, q-0114, q-0115 ES, q-0116, q-0117, q-0118); q-0114 is now basic.
- **Targeted re-review:** the independent top-model agent passed all 8 changed questions (single key, plausible distractors, honest difficulty, explanations).
- **Scope:** confirmed by agents.

**Human-approved: 0.** Details: `reviews/ts-2.4.md`.

## Summary — 2026-11-28 (TS 2.3)

q-0100…q-0109: 10 questions, all **quality-assured**. Scenarios: sc-3 ×6, sc-6 ×3 and sc-1 ×1. q-0106 is **complementary** and excluded from the official simulator, because it depends on docs-only model restrictions (X-08).
- **Round 1:** independent top-model and Sonnet agents.
- **Targeted re-review:** one independent top-model agent checked the 6 changed questions, both technically and for ES equivalence.
- **Scope:** confirmed by agents.

**Human-approved: 0.** Details: `reviews/ts-2.3.md`.

## Summary — 2026-11-28 (TS 2.2)

q-0090…q-0099: 10 questions, all **quality-assured**. Scenarios: sc-1 ×6, sc-3 ×2 and sc-4 ×2.
- **Round 1:** independent top-model and Sonnet agents.
- **Targeted re-review** of the 9 changed or new questions.
- **q-0097, q-0098, q-0099** were fixed with the reviewers' exact EN text (`pass-after-fix`), and their ES was checked by an independent agent.
- **Scope:** exam-core confirmed by agents.

**Human-approved: 0.** Details: `reviews/ts-2.2.md`.

## Summary — 2026-11-28 (TS 2.1)

q-0076…q-0085: 10 questions, all **quality-assured**. Scenarios: sc-1 ×3, sc-3 ×4 and sc-4 ×3.
- **Round 1:** independent top-model agent (technical) and Sonnet agent (pedagogical/bilingual).
- **Targeted re-reviews** of the changed questions: q-0078–q-0083 changed; q-0084 and q-0085 are new.
- **Fixes with the reviewer's exact text** are logged as `pass-after-fix`. ES wording written by the coordinator was checked by an independent agent.
- **Scope:** exam-core confirmed by agents.

**Human-approved: 0.** Details: `reviews/ts-2.1.md`.

## Lexical re-validation — 2026-11-28 (Domain 1 closure)

q-0001, q-0002, q-0007, q-0011–q-0016, q-0019, q-0020, q-0023, q-0024, q-0044, q-0049, q-0054, q-0055 and q-0062 changed only by the terminology substitutions of `scripts/terminology.py` ("añadir" → "agregar", "reportar" → "informar", "hand-off" → "handoff"). `python3 scripts/terminology.py --carry-reviews` re-applied the map to the reviewed text and confirmed it yields exactly the new `content_hash`, then restored each review trail and appended a `lexical-revalidation` entry (reviewer type **automated**). A word-level diff of the 18 questions against (development commit) shows exactly 31 changes and nothing else: Añadir→Agregar ×8, hand-off→handoff ×8, añade→agrega ×6, hand-offs→handoffs ×4, añadir→agregar ×2, añada→agregue ×1, añaden→agregan ×1, reportados→informados ×1 ("vacíos informados por la síntesis", same meaning). No academic content changed, so no targeted agent review was required. A question whose content changes beyond these substitutions falls back to `draft` and needs a full review.

## Summary — 2026-11-25 (TS 1.1)

| Question | Scenario | Type | Difficulty | K/S | Status | Notes |
|---|---|---|---|---|---|---|
| q-0001 | sc-1 | single | basic | S1, S3 | quality-assured | |
| q-0002 | sc-3 | single | intermediate | K2, S2 | quality-assured | Stem simplified after round 1 |
| q-0003 | sc-1 | multiple (2) | basic | K1, S1 | quality-assured | Key changed to b+e (cue removal) |
| q-0004 | sc-4 | single | intermediate | K3 | quality-assured | |
| q-0005 | sc-1 | single | intermediate | K3 | quality-assured | |
| q-0006 | sc-3 | multiple (2) | advanced | S3 | quality-assured | Near-miss distractors; key a+d |
| q-0007 | sc-4 | single | advanced | S3 | quality-assured | |
| q-0008 | sc-1 | single | intermediate | S2 | quality-assured | Distractor b explanation corrected (API merges turns) |
| q-0009 | sc-3 | single | intermediate | S2 | quality-assured | |
| q-0010 | sc-1 | single | advanced | K1 | quality-assured (after fix) | Docs-based, complementary |
| q-0011 | sc-4 | single | basic | K1 | quality-assured | |
| q-0012 | sc-3 | multiple (2) | advanced | S2 | quality-assured | Key c+d |
| q-0013 | sc-4 | single | intermediate | K2, S2 | quality-assured (after fix) | New in round 1; stem corrected in round 2 |
| q-0014 | sc-1 (+TS 1.4) | single | advanced | K3 | quality-assured | New in round 1 (hybrid design) |

Totals: 14 questions; 11 single and 3 multiple response; 3 basic, 6 intermediate and 5 advanced. Scenarios: sc-1 ×6, sc-3 ×4, sc-4 ×4. **Human-approved: 0.**

Details of each review round: `_docs/reviews/ts-1.1.md`.

## TS 4.5 (q-0248 to q-0259), 2026-12-05

Agent reviews only. Details in `_docs/reviews/ts-4.5.md`. SC-6 simulator risk record unchanged.

## TS 4.6 (q-0260 to q-0271), 2026-12-05

Quality-assured by independent agents; no human validation. Eligible by scenario 1 to 6: 35, 44, 30, 63, 35, 33. Details: `_docs/reviews/ts-4.6.md`, `_docs/reviews/domain-4.md`.

## TS 5.1 (q-0272 to q-0283), 2026-12-06

Quality-assured by independent agents; no human validation. q-0281 is complementary and not simulator-eligible. Details: `_docs/reviews/ts-5.1.md`. Simulator scenario-coverage risk record unchanged.

## TS 5.2 (q-0284 to q-0295), 2026-12-06

Quality-assured by independent agents; no human validation. q-0293 is complementary and not simulator-eligible. Details: `_docs/reviews/ts-5.2.md`. Simulator scenario-coverage risk record unchanged.

## Current eligible questions by scenario (2026-12-06, from the data)

sc-1 50, sc-2 44, sc-3 35, sc-4 64, sc-5 35, sc-6 34 (262 of 291). Scenario 6 has the fewest. The README figures are now checked by `tests/unit/test_readme_figures.py`; before this they had drifted (they showed the TS 5.1 figures).

## TS 5.3 (2026-12-06)

Eligible by scenario now: sc-1 52, sc-2 44, sc-3 43, sc-4 64, sc-5 35, sc-6 35 (273 of 303); sc-5 and sc-6 tie for fewest; viability is still not demonstrated.

q-0296 to q-0307 quality-assured by independent agents; no human validation. q-0306 is complementary (docs-backed) and not simulator-eligible. q-0296 and q-0299 were rewritten after the first pedagogical review. Details: `_docs/reviews/ts-5.3.md`.

## TS 5.4 (2026-12-06)

q-0308 to q-0319 quality-assured by independent agents; no human validation. q-0318 is complementary (docs-backed) and not simulator-eligible. Seven of the first-version questions were rewritten after the first pedagogical review. Details: `_docs/reviews/ts-5.4.md`. Simulator scenario-coverage risk unchanged: eligible per scenario 52, 46, 45, 71, 35, 35 (284 of 315); sc-5 and sc-6 are still the lowest; no filler questions were generated.

## TS 5.5 (2026-12-06)

q-0320 to q-0331 quality-assured by independent agents; no human validation. All twelve are scenario 6 and each tag was judged genuine from its stem (not a quota fill). q-0330 is complementary (docs-backed) and not simulator-eligible. Five first-version questions were rewritten after the first pedagogical review. Details: `_docs/reviews/ts-5.5.md`. Simulator scenario-coverage risk: eligible per scenario 52, 46, 45, 71, 35, 46 (295 of 327); sc-5 (35) is now the lowest; no filler questions were generated, and the gap is for scenario-5 units to fill only if their content genuinely belongs there.

## TS 5.6 (2026-12-06)

q-0332 to q-0343 quality-assured by independent agents; no human validation. All twelve are scenario 3 and each tag was judged genuine from its stem. q-0341 is complementary (docs-backed) and not simulator-eligible. Questions were rewritten in three rounds after the pedagogical reviews. The topic is affected by discrepancy X-29, so these questions must not enter a scored simulator until it is resolved. Details: `_docs/reviews/ts-5.6.md`.

## 2026-12-07: X-29 closed and bank statistics

X-29 was resolved (the topics are in scope); the earlier notes that questions of affected units must stay out of a scored simulator are superseded. No flag had been changed: 306 of 339 questions are simulator-eligible, 33 are complementary and stay out. Human-approved: 0. Domain counts 75/51/69/72/72 (eligible 69/47/55/69/66). Multiple response: 22, all eligible. Single-response key is the longest option in 14.8 % (EN) and 13.6 % (ES) against about 27 % and 26 % expected by chance given ties; stored positions 77/94/80/66, with options shuffled at display time. No question was edited.
