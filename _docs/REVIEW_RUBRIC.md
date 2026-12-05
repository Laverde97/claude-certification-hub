# Technical and pedagogical review rubric

Applied by an **independent reviewer**, meaning an agent that did not author the content in the same context, or the author. The reviewer type is always recorded. Word counts and section checks only detect incomplete content; they never substitute for this rubric.

Score each criterion 0–3: 0 absent · 1 superficial or partly wrong · 2 adequate · 3 strong. A unit is **accepted** when no criterion scores below 2 and the technical block averages ≥ 2.5.

## A. Technical

| # | Criterion | 3 means |
|---|---|---|
| A1 | Accuracy | Every claim is correct against the guide and current docs; discrepancies are labelled |
| A2 | Traceability | Each section maps to TS knowledge and skills items with guide page; docs references carry URL, version and date |
| A3 | Implementation | Code is runnable (mock mode) and tested; versions are pinned; expected output is shown and real |
| A4 | Architectural reasoning | Explains *why*, with alternatives and conditions of applicability |
| A5 | Trade-offs | Explicit costs, risks and when the opposite choice wins |
| A6 | Failure scenarios & debugging | Realistic failures, symptoms, root-cause reasoning and diagnostic steps |
| A7 | Scope discipline | Out-of-scope material is clearly marked as complementary |

## B. Pedagogical

| # | Criterion | 3 means |
|---|---|---|
| B1 | Objective | Measurable objective aligned with the TS |
| B2 | Progression | Concept → example → practice → assessment, from basic to advanced |
| B3 | Exercises | Graded exercises with explained, collapsible solutions |
| B4 | Assessment alignment | Self-check questions test judgement, not recall of wording |
| B5 | Anti-patterns | Common mistakes are shown and corrected, not just listed |
| B6 | Clarity | Precise, concise, professional prose; terms defined |
| B7 | Bilingual equivalence | Spanish matches English in depth and accuracy; terminology is consistent |

## Record format (stored in `coverage.json` → `rubric`)

```json
{ "reviewer": "agent|author", "date": "YYYY-MM-DD", "scores": { "A1": 3, "…": 2 }, "notes": "…", "accepted": true }
```
