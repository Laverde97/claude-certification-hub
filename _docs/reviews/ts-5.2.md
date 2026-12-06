# TS 5.2 review record (agent reviews only, no human validation)

Date: 2026-12-06. One author agent; two separate read-only agents.

## Round 1
- Technical: one blocking defect (q-0288: the key was not safely unique under the guide's demand-versus-preference rule); non-blocking: mock result shapes versus the documented ones, one table cell, an exercise answer, a slightly unrealistic exercise.
- Pedagogical, bilingual and originality: blocking: a Spanish-visible contradiction in one example, q-0290 too close to a guide sample question, q-0292 and q-0293 duplicating a page callout and a self-check, the requirement table close to the guide's bullets. B4 and B5 were 2: several questions only restated page sentences, and some anti-patterns were only tabulated.

## Fixes, re-reviews and confirmation
- Added worked, output-backed demonstrations for the anti-patterns that were only tabulated (over-asking, disclosing candidates, offering a menu, hedged improvising); rewrote the weakest distractors; rewrote questions and moved duplicates out of the questions.
- Technical A1 to A7 = 3. Pedagogical B1 to B7 = 3 (B4 reaches 3 after the last two duplications were removed).
- A self-check wording about hooks was tightened after I read the permissions page (hooks are the first step and can deny; an allow rule or the permission mode can approve before the callback). All 12 questions pass; scope and scenario tags confirmed. q-0293 is complementary and not simulator-eligible.

## Known limits
- Nothing was run against the Agent SDK; the gate is a mock written from the documentation.
- q-0289 keeps options that echo a list on the page (recognition rather than a new judgement); accepted by the reviewer.
- Originality screening and reading are not a legal assessment.
