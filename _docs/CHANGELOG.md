# Changelog

## 2026-12-07 — Stabilisation after external audit (local, not published)

- Fixed the literal "null" shown in practice cards, answer feedback and unit progress.
- X-29 closed: visual rendering shows the 13 topics are in scope; scope caveats removed in EN and ES; enforcement script archived.
- README no longer says the site is not deployed; stale status text for TS 5.6 and nine coverage notes corrected.

## 2026-12-06 — TS 5.6 published as an unofficial preview

- TS 5.6 is live as a preview, with the open scope caveat (X-29) disclosed on the certification page and in the unit; wording that implied confirmed exam coverage was removed. Read-only simulator feasibility assessment and Lab 01 brief added to the development records.

## 2026-12-06 — TS 5.6 and curriculum closure

- TS 5.6 (sources and uncertainty in synthesis), EN/ES, with 12 original questions (q-0332 to q-0343), six runnable simulated examples and a documented-behaviour section (Citations and Search results). Accepted by independent agent review (not human validation); all 30 units are now built. Source D-35, discrepancy X-30 added; X-29 stays an open Gate 3 blocker.

## 2026-12-06 — TS 5.5 (published as a preview) and X-29 caveat

- TS 5.5 (human review and calibrated confidence), EN/ES, with 12 original questions (q-0320 to q-0331), a calibration-and-sampling teaching model and six runnable examples. Accepted by independent agent review (not human validation). Source D-34, discrepancies X-28 and X-29 added; X-29 records that the guide's out-of-scope list overlaps in-scope task statements; the site now carries a visible scope caveat (EN/ES) and TS 5.5 is live.

## 2026-12-06 — TS 5.4

- TS 5.4 (context in large codebase exploration), EN/ES, with 12 original questions (q-0308 to q-0319), a window/subagent/notes/manifest teaching model and six runnable examples. Accepted by independent agent review (not human validation). Discrepancy X-27 and source D-33 added.

## 2026-12-06 — TS 5.3 Spanish wording

- Spanish pages of TS 5.3 independently read in full; agreement errors and gap-sense terminology corrected.

## 2026-12-06 — TS 5.3

- TS 5.3 (how failures travel between agents), EN/ES, with 12 original questions (q-0296 to q-0307). Accepted by independent agent review (not human validation).

## 2026-12-06 — README figures

- README scenario figures and status corrected; a test now compares them with the data.

## 2026-12-06 — TS 5.2

- TS 5.2 (when to escalate or ask for clarification), EN/ES, with 12 original questions. Agent-reviewed only.

## 2026-12-06 — TS 5.1 (Domain 5 begins)

- TS 5.1 (keeping key facts through long conversations), EN/ES, with 12 original questions, and the Domain 5 index. Agent-reviewed only.

## 2026-12-05 — TS 4.6 and Domain 4 closure

- TS 4.6 (review with several instances or passes), EN/ES, with 12 original questions. Agent-reviewed only.
- TS 3.6 updated where current documentation now recommends a fresh reviewer (X-23).
- Domain 4 closed: record in `_docs/reviews/domain-4.md`.

## 2026-12-05

- TS 4.6 (reviewing with several instances or passes), EN/ES, with 12 original questions (q-0260–q-0271). Not yet reviewed.
- TS 4.6: changes applied from two agent reviews (originality, tags, wording).
- TS 3.6 (accepted unit): only the sentences saying the documentation did not state independent review were updated (EN/ES; X-23).
- TS 4.5 (processing work in batches), EN/ES, with 12 original questions. Reviewed by agents only.
- The site no longer requests fonts from third-party servers.

## 0.22.0 — 2026-12-04 · Originality remediation and public presentation

- 43 Domain 1 knowledge and skills items and other passages rewritten in original wording (EN/ES); material adapting guide sample questions replaced.
- Originality screen extended to every unit and text file (`paraphrase_check.py --all`).
- Task-statement and lab headings replaced by this project's own descriptions; requirement rows, q-0041 and other questions rewritten after a Spanish originality review.
- Spanish lesson prose reviewed domain by domain by agents; close wording rewritten in EN and ES.
- Web preview: bilingual preview banner, noindex, generated progress figures, internal records stripped from the published data; English pages, example code and outputs rewritten where close to the guide.
- Bilingual README; allowlisted export tool for a public snapshot.
- Partial-render guard and test-server connection queue (see the test report).

## 0.21.0 — 2026-12-04 · Domain 4: TS 4.4

- **TS 4.4 — validation, retry and feedback loops for extraction quality.** Accepted by rubric (independent agents; technical 3,0; pedagogical 2,71 → 3,0; no human validation).
  - 4 examples; 12 questions q-0236…q-0247; 5 glossary terms and 12 flashcards.
  - Deterministic mock extractor (no API calls); discrepancy X-21 labelled.

## 0.20.0 — 2026-12-04 · Domain 4: TS 4.3

- **TS 4.3 — structured output with tool use and JSON schemas.** Accepted by rubric (independent agents; technical 2,71 → 3,0 and pedagogical 2,43 → 3,0; no human validation).
  - 4 examples; 12 questions q-0224…q-0235; 5 glossary terms and 12 flashcards.
  - Discrepancies X-08 (forced `tool_choice`) and X-21 (`strict: true`) labelled in the unit.
- **TS 4.2 correction** (commit (development commit)): targeted review of post-confirmation question edits.

## 0.19.0 — 2026-12-01 · Domain 4: TS 4.2

- **TS 4.2 — few-shot prompting for consistency and quality.** Accepted by rubric (independent agents; technical 2,86 → 3,0 and pedagogical 2,71 → 3,0 after two fix cycles and a final targeted confirmation; no human validation).
  - Mock literal and reasoning readers over three tools and four cues; slot and lapse tables for zero, one, two and four examples; the guide's two-to-four range; acceptable patterns against genuine issues; extraction with null and invented values; how to tell fit from transfer.
  - 4 examples; 12 questions q-0212…q-0223 (q-0223 complementary); 5 glossary terms and 12 flashcards.
- **Corrections:** the 10/10 result is labelled a fit, not a forecast; the literal reader's 5/10 is stated correctly; three questions that recycled unit exercises were rewritten; keys rebalanced to a = 3, b = 4, c = 3, d = 2.
- **Domain 4 index** (EN/ES): TS 4.2 now shows as Available/Disponible with the agent-review note.

## 0.18.0 — 2026-11-30 · Domain 4: TS 4.1

- **Domain 4 index** (EN/ES) and **TS 4.1 — explicit criteria in prompts.** Accepted by rubric (independent agents; A 2,86 → 3,0 after one fix cycle and targeted re-review; no human validation).
  - Mock reviewer comparing vague, "be conservative" and explicit categorical prompts (precision, recall, false positives); developer-trust model; category triage with a temporary disable and a precision bar; severity criteria with examples.
  - 4 examples; 12 questions q-0200…q-0211 (q-0210 complementary); 8 glossary terms and 16 flashcards.
- **Layout fix:** the Domain 1–3 index tables are wrapped in `.table-responsive` (they overflowed by 15–34 px at 375 px).

## 0.17.0 — 2026-11-29 · Domain 3 closure

- **Cross-unit audit** by an independent top-model agent (not human validation); all fixes applied in EN and ES:
  - TS 3.1 now states that the built-in Explore and Plan subagents start without CLAUDE.md (consistent with TS 3.4); TS 3.2 describes `context: fork` without an unsupported claim about CLAUDE.md; TS 3.6 no longer says an independent `-p` reviewer lacks project standards (only under `--bare`).
  - Domain map edges match real dependencies; TS 3.4 row cites pp. 14–15; TS 3.6 prerequisites pill completed (and shortened to fit 375 px).
  - Discrepancy callouts unified as `.callout-warning`, as in Domain 2; glossary `iterative-refinement` (TS 1.2) renamed to separate it from TS 3.5; four glossary cross-references.
- **Domain 3 complete:** TS 3.1–3.6 accepted by rubric (agent review), 72 questions q-0131…q-0199 (with q-0164…q-0175 for TS 3.4).

## 0.16.0 — 2026-11-29 · Domain 3: TS 3.6

- **TS 3.6 — Claude Code in CI/CD.** Accepted by rubric (independent agents; A 2,71 → 3,0 after one fix cycle and targeted re-review; no human validation).
  - Mock `claude -p` runner (no hang, denied permissions, exit codes); findings pipeline from `structured_output` to inline PR comment payloads; de-duplication across commits with prior findings; self-review versus independent review and test generation with existing tests.
  - 4 examples; 12 questions q-0188…q-0199 (q-0195, q-0196, q-0197 complementary); 5 glossary terms and 13 flashcards.
- **Sources:** D-26 registered; discrepancy X-20 (`--bare`, recommended for calls that don't need hooks, skips CLAUDE.md and hooks).
- **Tooling:** the builder brief now forbids `pgrep -f`, duplicate or `&`-launched builds, and logs inside the repository or worktrees.

## 0.15.0 — 2026-11-29 · Domain 3: TS 3.5

- **TS 3.5 — iterative refinement.** Accepted by rubric (independent agents; A 2,86 → 3,0 after one fix cycle and targeted re-review; no human validation).
  - Ambiguous transformation spec resolved by 2–3 input/output examples; test-first loop with edge cases and a performance budget; interview generator for an unfamiliar domain; batching versus sequential fixing over an interaction graph.
  - 4 examples; 12 questions q-0176…q-0187 (q-0185 complementary); 4 glossary terms and 11 flashcards.
- **Sources:** D-25 registered (best practices and common workflows, verbatim parts only).

## 0.14.0 — 2026-11-29 · Domain 3: TS 3.4

- **TS 3.4 — plan mode vs direct execution.** Accepted by rubric (independent agents; A 2,71 → 3,0 after one fix cycle and targeted re-review; no human validation).
  - Task classifier on guide-backed signals (size needs a second signal); rework cost model; context-budget simulator with an Explore-style subagent; combined Explore → plan → direct workflow.
  - 4 examples; 12 questions q-0164…q-0175 (q-0171, q-0175 complementary); 5 glossary terms and 13 flashcards.
- **Sources:** D-24 registered (plan mode, Explore and Plan subagents); discrepancy X-19 (plan mode still runs exploratory shell commands).
- **Fix:** TS 3.4 gains the missed skill S4 (guide p. 15: plan mode for investigation, then direct execution), mapped to existing sections, examples, exercises and q-0172.

## 0.13.0 — 2026-11-29 · Domain 3: TS 3.3

- **TS 3.3 — path-scoped rules.** Accepted by rubric (independent agents; A 2,43 → 3,0 after one fix cycle and targeted re-reviews; no human validation).
  - Glob matcher following the documented semantics (base directory, `*.md` anywhere vs `/*.md`, braces with a budget); rule loader with Read/Write/Edit and Bash-read triggers and a token estimate; rule-versus-directory-CLAUDE.md comparison; diagnosis of rules that never fire or always load.
  - 4 examples; 11 questions q-0153…q-0163 (q-0159, q-0161 complementary); 5 glossary terms and 12 flashcards.
- **Discrepancies:** X-18 recorded ("when editing" vs any read, write or edit); X-05 and D-12 extended with verbatim glob semantics.

## 0.12.0 — 2026-11-29 · Domain 3: TS 3.2

- **TS 3.2 — custom slash commands and skills.** Accepted by rubric (independent agents; A 2,71 → 3,0 after one fix cycle and targeted re-review; no human validation).
  - Registry resolving enterprise, personal, project skills and legacy commands with collision rules; frontmatter parser (`argument-hint`, `$ARGUMENTS`/`$0`, appended `ARGUMENTS:`); `context: fork` simulator; skill-versus-CLAUDE.md chooser and personal-variant check.
  - 4 examples; 11 questions q-0142…q-0152 (q-0148, q-0150, q-0151 complementary); 6 glossary terms and 13 flashcards.
- **Discrepancy** X-17 (`allowed-tools` pre-approves, does not restrict), confirmed verbatim; D-10 re-verified.

## 0.11.0 — 2026-11-29 · Domain 3: TS 3.1

- **Domain 3 index** (EN/ES) and **TS 3.1 — CLAUDE.md hierarchy and modular organisation.** Accepted by rubric (independent agents; A 2,71 → 3,0 after one fix cycle and targeted re-review; no human validation).
  - Memory loader resolving the hierarchy for a launch directory and touched files; `@import` expansion with a four-hop limit and code-span skipping; a `/memory`-style report (teaching model) for diagnosis; a splitter from a monolith to `.claude/rules/` files.
  - 4 examples; 11 questions q-0131…q-0141 (q-0133, q-0134, q-0138 complementary); 6 glossary terms and 14 flashcards.
- **Sources:** D-12 re-verified; X-05 and X-06 extended (`CLAUDE.local.md` not ignored automatically; `/memory` lists memory file locations).

## 0.10.0 — 2026-11-29 · Domain 2 closure

- **Cross-unit audit** by an independent top-model agent (not human validation); all fixes applied in EN and ES:
  - TS 2.4 no longer describes `allowed_tools` as a restriction (consistent with TS 2.3 and X-11); restriction belongs in the agent definition.
  - TS 2.1 links TS 2.2/2.3 (no longer "in preparation") and TS 2.3 `#options`; TS 2.4 cites TS 2.1's description checklist instead of re-explaining it and links TS 2.5 `#default-tools`.
  - X-16 attribution and callout type harmonised; prerequisite pills of TS 2.3 and 2.4 match their tables; domain map gains TS 2.2 → TS 2.3.
  - Glossary: `is-error` points to the MCP `isError`; `term_es` capitalisation unified.
- **Domain 2 complete:** TS 2.1–2.5 accepted by rubric (agent review), 51 questions q-0076…q-0130.

## 0.9.0 — 2026-11-29 · Domain 2: TS 2.5

- **TS 2.5 — built-in tools.** Accepted by rubric (independent agents; A1 and B4 2 → 3 after one fix cycle and targeted re-review; no human validation).
  - In-memory repo with Grep-like (content mode) and Glob-like search and a tool selector modelling the default tool set, `--tools` and `--allowedTools`.
  - Edit simulator with unique anchors and the Read + Write fallback; incremental explorer tracing callers through wrapper modules.
  - 4 examples; 11 questions q-0120…q-0130 (q-0127, q-0129 complementary); 5 glossary terms and 13 flashcards.
- **Discrepancy** X-14 refined (`--tools` vs `--allowedTools`, Grep output modes).
- **Tooling:** `sync_shared.py` generates outputs only for `ex<n>` modules.

## 0.8.0 — 2026-11-28 · Domain 2: TS 2.4

- **TS 2.4 — MCP server integration.** Accepted by rubric (independent agents; A1 and B4 2 → 3 after one fix cycle and targeted re-review; no human validation).
  - Mock config resolver with documented scope precedence (local > project > user, no field merging), `${VAR}`/`${VAR:-default}` expansion and a committed-secret lint.
  - Tool discovery and description quality versus built-ins; MCP resources as a catalogue; community-versus-custom server decision.
  - 4 examples; 10 questions q-0110…q-0119 (q-0113 complementary); 4 glossary terms and 11 flashcards.
- **Discrepancy** X-16 (tool search defers definitions; `local` scope) with a labelled callout; D-21 extended with verified configuration warnings and headless behaviour.

## 0.7.0 — 2026-11-28 · Domain 2: TS 2.3

- **TS 2.3 — tool distribution across agents and tool choice.** Accepted by rubric (independent agents; B4 2 → 3 after targeted re-score; no human validation).
  - Role manifests and an out-of-role audit.
  - A constrained `load_document` (scheme, host, credentials and traversal checks).
  - A scoped `verify_fact` with coordinator routing.
  - A mock model that honours `tool_choice`.
  - X-08 callouts.
  - 10 questions q-0100…q-0109 (q-0106 complementary).
  - 5 glossary terms and 12 flashcards.
- **Cross-links:** TS 1.3 now points to the TS 2.3 role manifests, and omitting `tools` is described as inheriting the available tools. TS 2.1 `#overlap` links to TS 2.3.
- **Discrepancies** X-14 (Glob/Grep left out of the default tool set on macOS, Linux and WSL) and X-15 (read-before-edit by model) recorded for TS 2.5.
- **Tooling:** `terminology.py` flags the wrong UI label «Mostrar español». The builder brief has a privacy rule for credential-in-URL examples.

## 0.6.0 — 2026-11-28 · Domain 2: TS 2.2

- **TS 2.2 — structured error responses for MCP tools.** Accepted by rubric (independent agents; technical 2.71 → 3.0 after targeted re-score; no human validation).
  - Mock MCP-style server and agent recovery policy.
  - `errorCategory`/`isRetryable` labelled as application convention, not part of the MCP spec.
  - 4 examples with real outputs.
  - 10 questions q-0090…q-0099.
  - 6 glossary terms and 14 flashcards.
- **Builder brief:** a privacy rule was added (no email addresses, even fictional ones).

## 0.5.0 — 2026-11-28 · Domain 2: TS 2.1

- **TS 2.1 — tool interfaces with clear descriptions and boundaries.** Accepted by rubric (independent agents; no human validation).
  - Domain 2 landing page.
  - Teaching router and description linter.
  - 4 examples with real outputs.
  - 10 questions q-0076…q-0085.
  - 5 glossary terms and 12 flashcards.
- **Tooling:**
  - `scripts/record_review.py` records review steps in pipeline order and scope confirmation.
  - (internal document) builds isolated commit trees while other units are in progress.
  - `scripts/paraphrase_check.py` and `scripts/extract_guide_text.py` check unit K&S text against the private guide extract.
  - (internal document).
  - `scripts/terminology.py` also flags «la falla» used as a noun.
- **Data:** term-only flashcards for the TS 2.1 terms, as the flashcard schema requires.

## 0.4.0 — 2026-11-28 · Domain 1 closed

- **Units.** TS 1.1–1.7 accepted by rubric (independent agents only; no human validation). 75 questions, all `quality-assured`.
- **Terminology.** Added `scripts/terminology.py`, a deterministic lint and fixer with a pytest guard. It applied 162 substitutions across pages, data, code and question sources: EN "handoff", ES "agregar" and "informar". Official task-statement titles were left unchanged.
- **Lexical re-validation.** 18 questions changed only by those substitutions. Their review trail was restored after an automated check that re-applying the map to the reviewed text reproduces the new `content_hash`. This is logged as `lexical-revalidation` (new schema step).
- **Reproducible clean build.** `scripts/build.py` now syncs `shared/` and generates the include fragments before `quarto render`. Quarto resolves includes before its pre-render hook, so a fresh checkout without `*/_generated/` failed, which an isolated worktree build exposed.
- **Cross-unit audit.** An independent agent found no contradictions or harmful redundancy. Applied fixes: 1 broken anchor, 9 missing cross-unit links, 4 ES noun uses of «falla», ES «del task statement», «» quotation marks in TS 1.4, 1.5 and 1.7 (ES), and domain map dependencies.

## 0.3.0 — 2026-11-25 · Gate 2 closed

- **Re-scoring.** TS 1.1 was re-scored by fresh independent agents. Round 1 average 2.43 (not met) → re-score of (development commit) 2.71 (met) → re-score of (development commit) 3.00 (met). All minor findings were fixed, and the post-scoring fixes were verified by another agent.
- **Discrepancy register.** Restructured with condition scoping (model, version, configuration) and five categories; pending points are kept explicit.
- **Question scope metadata.** `scope` and `simulator_eligible` added, with `metadata_log` and an automated plus an agent eligibility check. `officialPool()` excludes complementary items (q-0008, q-0010, q-0013).
- **Learning dimensions.** Four of them: studied, exercises completed, knowledge assessed, competence demonstrated, plus a mastery rule. The hub now counts units *studied*.
- **Build and examples.** Incremental build modes added. Example 4 gained an input-token budget, a per-tool failure cap and truncation evidence.

## 0.2.0 — 2026-11-25 · Phase 2 pilot: TS 1.1 (Gate 2)

- **Documentation check.** The seven open points (X-01…X-07) and three new ones (X-08…X-10) were verified against official docs; the results are in `DISCREPANCIES.md`, `SOURCE_REGISTRY.md` §S-04 and a public "Guide vs current documentation" section on the Resources page.
- **TS 1.1 unit, EN and ES.** A hub page and 5 sections (foundations, loop mechanics, implementation, production engineering, practice), plus a Domain 1 page and sidebar entries.
- **Code.** 5 progressive Python examples on a contract-enforcing mock client (stdlib only; optional `--live`). Pages include the code and its real outputs from the build; the SDK is pinned to `anthropic==2.14.0` for offline type validation.
- **Assessment.** 14 original bilingual questions with per-distractor explanations, a six-status review pipeline with content hashes, and a strict validator (structure, translation, coverage, length and key cues). The interactive practice set has a bilingual mode, retry and bookmarks.
- **Study aids.** Bilingual glossary (12 terms, searchable in both languages); flashcards (12 term cards and 4 scenario cards) with Leitner scheduling; section and objective tracking that completes the unit across languages.
- **Reviews.** Two rounds of independent agent review (technical; pedagogical and bilingual), then an independent verification round; all findings addressed (`reviews/ts-1.1.md`).
- **Accessibility and layout.** Token-themed Mermaid, `a11y` syntax highlighting, accessible collapsible callouts, breadcrumb contrast and target size, wrapping of long code; `serve.py` made robust during rebuilds.

## 0.1.0 — 2026-11-25 · Phases 0–1 (infrastructure and design)

- Independent repository created (`main` with the initial skeleton; work on `feat/certification-learning-hub`).
- Canonical curriculum data from the official guide v1.1: `blueprint.json` (5 domains, 30 TS with guide pages, 6 scenarios, 4 exercises, guide SHA-256), the initial `coverage.json` and `registry.json`, plus JSON Schemas.
- Bilingual architecture: two Quarto projects (`en/`, `es/`) with separate navbars and search indexes; a shared layer synced by `scripts/sync_shared.py`; `scripts/build.py` assembles `_site/` (root redirect, 404, page map); `scripts/serve.py` serves under the Pages subpath.
- Shared JS: path mapping for the ES|EN switcher (keeps page and anchor, ancestor fallback), a language-independent progress store (validation, corruption backup, export/import/reset), an i18n translator, components (certification hub, progress summary, blueprint bars, progress tools) and a navbar active-state fix.
- Original visual identity (terracotta/beige/graphite; light and dark) with WCAG-checked tokens.
- Pages in both languages: home, certifications hub, CCAR-F overview, domains, study plan, labs, exam simulator, resources, progress and about. Planned features are labelled as planned.
- Tests: pytest (data, parity, privacy, contrast, rendered site), `node --test`, and Playwright with axe under the subpath.
- Docs, modular `.claude/rules/`, eight scoped skills, `validate.yml` and a disabled-by-default `publish.yml`.
