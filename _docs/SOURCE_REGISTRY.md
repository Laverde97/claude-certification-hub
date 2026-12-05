# Source registry

Every source used by the platform, with what it supports. Consultation dates use ISO format.

## S-01 · Official exam guide (authority on exam scope)

| Field | Value |
|---|---|
| Title | *Claude Certified Architect – Foundations — Exam Guide* (Claude Certification Program) |
| Exam code | CCAR-F |
| Version | 1.1 (document control: 1.0 July 2026 — formatting; 1.1 November 2026 — registration, identification and support updates) |
| Effective | November 2026 |
| File name | `Claude_Certified_Architect_-_Foundations_Exam_Guide.pdf` |
| Pages | 42 |
| Size | 459,817 bytes |
| SHA-256 | `d4b17b38f6e82efb6ffca39c7ae51eec47a3ab8efb3288d1a7c2b4c444323e01` |
| Location | Author's local copy, read in place; the path is recorded only in git-ignored `_private/LOCAL_SOURCES.md`. Not redistributed. |
| Public URL | Distributed through the Anthropic Partner Academy certification page (guide §11). No stable public URL verified; none is cited. |
| Consulted | 2026-11-25, read in full (pp. 1–42) |

Sections used so far:

| Section | Pages | Used for |
|---|---|---|
| §1 About · §2 Audience | 1–2 | CCAR-F overview |
| §3 Exam details | 2 | Exam facts (home, overview, `blueprint.json.exam`) |
| §4 Blueprint | 3 | Domain weights |
| §5 Scenarios | 3–5 | Scenario list and primary domains |
| §6 Objectives (30 TS, knowledge and skills) | 5–24 | `blueprint.json` titles and pages; units from Phase 2 |
| §7–8 Preparation and exercises | 24–27 | Lab mapping |
| §9 Sample questions | 28–35 | Cited only; never reproduced |
| §10 Scoring | 35–36 | Scoring callout (no linear conversion) |
| §17 Appendix: technologies, in and out of scope | 39–42 | Out-of-scope note; scope checks |

## S-02 · Reference repository (architecture and visual inspiration, read-only)

An earlier website project by the author, inspected read-only on 2026-11-25. The following were reused as patterns, not copied: `_quarto.yml` (navbar, overlay search, breadcrumbs, `freeze: auto`), `styles.css` (tokens on `:root` / `body.quarto-dark`, hero and card grid), `.github/workflows/publish.yml` (quarto-actions to `gh-pages`) and the `CLAUDE.md` rules style. Nothing in that repository was modified.

## S-03 · Tooling verified locally

| Tool | Version | Verified how | Date |
|---|---|---|---|
| Quarto | 1.9.38 | Both projects render; `metadata-files`, `pre-render`, `respect-user-color-scheme`, `collapse-below` and theme light/dark behaved as configured | 2026-11-25 |
| Python | 3.14.4 | Build scripts; `uv sync` venv | 2026-11-25 |
| Node.js / npm | 24.19.0 / 11.17.0 | `node --test`, Playwright | 2026-11-25 |
| @playwright/test / @axe-core/playwright | 1.59.1 / 4.10.2 | e2e suite (reusing a cached Chromium headless shell) | 2026-11-25 |
| git / gh / Claude Code | 2.53.0 / 2.46.0 / 2.1.332 | `--version` only | 2026-11-25 |

## S-04 · Official technical documentation (verified 2026-11-25)

The pages were fetched by a documentation-research agent. Short evidence extracts and verdicts are in `DISCREPANCIES.md`. Pages that could not be fetched are listed as such.

| ID | Source (official) | URL | Version / date | Supports | TS |
|---|---|---|---|---|---|
| D-01 | Handling stop reasons | https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons | consulted 2026-11-25 | Seven `stop_reason` values; `max_tokens` with truncated `tool_use` → retry with a higher limit; `pause_turn` continuation | 1.1 |
| D-02 | Handle tool calls | https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls | consulted 2026-11-25 | `tool_use` (`id`, `name`, `input`) and `tool_result` (`tool_use_id`, `content`, `is_error`); results immediately after the call; results first in the content array | 1.1 |
| D-03 | Parallel tool use | https://platform.claude.com/docs/en/agents-and-tools/tool-use/parallel-tool-use | consulted 2026-11-25 | All results together in the next user message; `disable_parallel_tool_use` inside `tool_choice` | 1.1 |
| D-04 | Define tools | https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools | consulted 2026-11-25 | `tool_choice` options; forced options rejected on several newest models (X-08) | 2.3, 4.3 |
| D-05 | Tool runner | https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-runner | consulted 2026-11-25; status beta | `client.beta.messages.tool_runner`, `@beta_tool`; manual loop recommended for approvals and custom logging | 1.1 |
| D-06 | Models overview | https://platform.claude.com/docs/en/models/overview | consulted 2026-11-25 | Recommended starting model Claude Opus 5.5 (`claude-opus-5-5`) | 1.1 |
| D-07 | Message Batches | https://platform.claude.com/docs/en/build-with-claude/batch-processing | consulted 2026-11-25, re-verified 2026-12-05 (see D-28) | 50 % price, 24 h window, `custom_id`, batchable features (X-07) | 4.5 |
| D-08 | Claude Code subagents | https://code.claude.com/docs/en/sub-agents | consulted 2026-11-25 | Task tool renamed to Agent in v2.1.63; `Task` alias (X-01) | 1.2, 1.3 |
| D-09 | Agent SDK (Python) and subagents | https://code.claude.com/docs/en/agent-sdk/python ; …/agent-sdk/subagents | consulted 2026-11-25 | `allowed_tools`, `AgentDefinition`, `resume`, `fork_session`, `continue_conversation` (X-01, X-03) | 1.3, 1.7 |
| D-10 | Claude Code skills | https://code.claude.com/docs/en/skills | consulted 2026-11-25; re-verified 2026-11-29 | Commands merged into skills (`.claude/commands/` keeps working; a skill beats a command file of the same name); locations enterprise, personal `~/.claude/skills/`, project `.claude/skills/`, plugin (namespaced), nested; name collisions: enterprise over personal over project; frontmatter incl. `description`, `argument-hint`, `arguments`, `disable-model-invocation`, `user-invocable`, `allowed-tools`, `disallowed-tools`, `context`, `agent`, `background`, `model`, `paths`; `allowed-tools` pre-approves listed tools for the invoking turn and does not restrict others; `context: fork` runs the skill as the prompt of a new subagent without the conversation history (`agent` picks the type, default general-purpose); `argument-hint` is an autocomplete hint; `$ARGUMENTS`, `$0`/`$1` (0-based), and when no placeholder receives the input Claude Code appends `ARGUMENTS: <value>`; `disallowed-tools` removes tools while the skill is active and clears at the next message; skill bodies load only when used, descriptions are in context (X-02, X-17). The `allowed-tools` semantics were confirmed verbatim on 2026-11-29 by an independent agent; other frontmatter details come from a summary of the page | 3.2 |
| D-11 | Claude Code sessions and headless mode | https://code.claude.com/docs/en/sessions ; …/headless | consulted 2026-11-25 | `--resume`, `--fork-session`, `-p`, `--output-format`, `--json-schema` (X-03, X-04) | 1.7, 3.6 |
| D-12 | Claude Code memory | https://code.claude.com/docs/en/memory | consulted 2026-11-25; re-verified 2026-11-29 | CLAUDE.md hierarchy (managed, user, project `./CLAUDE.md` or `./.claude/CLAUDE.md`, `./CLAUDE.local.md`; subdirectory files load when Claude reads, writes or edits a file there); files are concatenated, not overriding, and those closer to the launch directory are read last; `@` imports (relative to the importing file, max four hops, skipped in code spans and blocks, approval dialog for external imports); `.claude/rules/` (recursive; rules without `paths` load at launch; path-scoped rules load on Read/Write/Edit of a matching file or a Bash read (`cat`, `head`); glob patterns are relative to the rule's base directory, `*.md` matches anywhere under it and `/*.md` only directly in it, `paths` accepts a YAML list or a comma-separated string, unparseable frontmatter loads the rule as unscoped (verbatim, 2026-11-29); `~/.claude/rules/`; symlinks); `/memory` lists the CLAUDE.md, CLAUDE.local.md and other memory file locations across user and project scopes, opens a selected file in the editor (creating it if missing) and toggles auto memory; the docs ask you to add `CLAUDE.local.md` to `.gitignore` (it is not ignored automatically); the working directory and every directory above it load at launch, and `CLAUDE.local.md` is appended after `CLAUDE.md` in the same directory; target under 200 lines per CLAUDE.md (X-05, X-06) | 3.1, 3.3 |
| D-13 | `anthropic` (PyPI) | https://pypi.org/project/anthropic/ | **2.14.0**, released 2026-11-24 | Version pinned for type validation; types inspected offline (`StopReason`, `Message`, `ToolResultBlockParam`) | 1.1 |
| D-15 | Building with extended/adaptive thinking | https://platform.claude.com/docs/en/build-with-claude/thinking | consulted 2026-11-25 | Thinking on by default on Claude Opus 5.5 and Haiku 5.5 (Opus 5 also on by default per thinking table); `display` omitted by default; blocks passed back unchanged | 1.1 |
| D-16 | Messages API reference | https://platform.claude.com/docs/en/api/messages/create | consulted 2026-11-25 | Consecutive same-role turns are combined into one turn | 1.1 |
| D-14 | `claude-agent-sdk` (PyPI) | https://pypi.org/project/claude-agent-sdk/ | 0.2.189, released 2026-11-25 | Recorded for later units; not installed | 1.2–1.7 |

Not fetched in this run: the Claude Code CLI reference page; the PyPI JSON endpoints were truncated, so the project pages were used. The Model Context Protocol specification, Quarto and GitHub Actions documentation are not yet needed by any authored unit; they are scheduled for the units and the publication phase that depend on them.

### Tooling added in Phase 2

| Tool | Version | Use |
|---|---|---|
| `anthropic` | 2.14.0 (uv group `live`, project `.venv`, Python 3.12) | Offline validation of mock response shapes; optional `--live` runs (never executed by the project) |

## S-05 · Official documentation for Domain 2 (verified 2026-11-28)

Fetched by a documentation-research agent. The verdicts are summarised here; differences from the guide are in `DISCREPANCIES.md`.

| ID | Source (official) | URL | Version / date | Supports | TS |
|---|---|---|---|---|---|
| D-17 | Define tools | https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools | consulted 2026-11-28 | `name`, `description`, `input_schema`; "at least 3–4 sentences" per description; optional `input_examples`, `strict`, `defer_loading`; `tool_choice` `auto`/`any`/`tool`/`none` and the restrictions with manual thinking and on the newest models (X-08) | 2.1, 2.3 |
| D-18 | Handle tool calls | https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls | consulted 2026-11-28 | `is_error: true` when the tool failed or the call was invalid | 2.2 |
| D-19 | MCP specification: tools | https://modelcontextprotocol.io/specification/latest/server/tools | spec 2026-07-28 | Protocol errors (JSON-RPC) vs tool execution errors (`isError: true`) | 2.2 |
| D-20 | MCP specification: resources | https://modelcontextprotocol.io/specification/latest/server/resources | spec 2026-07-28 | Resources identified by URI; `resources/list`, `resources/read`, `resources/templates/list` | 2.4 |
| D-21 | Claude Code MCP | https://code.claude.com/docs/en/mcp | consulted 2026-11-28 | Scopes local, project and user (`.mcp.json` / `~/.claude.json`); `--scope`; `${VAR}` and `${VAR:-default}` expansion; approval of project servers; `mcp__<server>__<tool>`; tool search; `@server:` resource mentions; precedence local > project > user with no field merging; warning for one name with different endpoints in several scopes; unset `${VAR}` without default warns and loads unexpanded; `ENABLE_TOOL_SEARCH` and `alwaysLoad`; `claude -p`/SDK runs load project servers without the approval prompt | 2.4 |
| D-22 | Claude Code tools reference | https://code.claude.com/docs/en/tools-reference | consulted 2026-11-28 | Read, Write, Edit (unique `old_string` or `replace_all`), Bash, Grep (ripgrep), Glob; read-before-edit conditions by model; Glob/Grep absent from the default tool set on macOS/Linux/WSL (X-14, re-verified 2026-11-28); read-before-edit rule by model (X-15) | 2.5 |
| D-23 | Agent SDK subagents and MCP | https://code.claude.com/docs/en/agent-sdk/subagents ; …/agent-sdk/mcp | consulted 2026-11-28 | `AgentDefinition.tools`, `disallowedTools`, `mcpServers`; `allowed_tools`, `mcp_servers`; `mcp__server__*` | 2.3, 2.4 |
| D-24 | Claude Code plan mode and built-in subagents | https://code.claude.com/docs/en/permission-modes ; …/common-workflows ; …/sub-agents | consulted 2026-11-29 | Plan mode: Claude "reads files, runs shell commands to explore, and writes a plan, but does not edit your source"; edits stay blocked until the plan is approved (except interactive sessions with bypass permissions available); enter with `Shift+Tab` (cycle `default` → `acceptEdits` → `plan`), `/plan` prefix or `--permission-mode plan`; approval options switch the session's permission mode ("Yes, and use auto mode" / "auto-accept edits", "Yes, manually approve edits", "No, keep planning"); best for "Exploring a codebase before changing it". Built-in Explore: "fast, read-only agent optimized for searching and analyzing codebases", Write/Edit denied, thoroughness quick / medium / very thorough, starts without CLAUDE.md; built-in Plan: research agent used during plan mode ("it delegates research to the Plan subagent" so that exploration output stays in a separate context window, per the independent reviewer's re-check on 2026-11-29); a subagent works in its own context "and returns only the summary". The docs give no multi-file or complexity threshold for choosing plan mode | 3.4 |
| D-25 | Claude Code best practices and common workflows | https://code.claude.com/docs/en/best-practices ; …/common-workflows | consulted 2026-11-29 (verbatim parts only) | Specific prompts that say what "fixed" looks like save a round of corrections; hand over what Claude needs instead of describing it; "Give Claude something it can run that comes back pass or fail", e.g. "run the auth tests after, and keep going until they pass", and ask for evidence (the command and its output); "Interview me until you could write the spec, then write it to SPEC.md" (Claude answers with multiple-choice questions), then build in a fresh session; `Esc` stops mid-action and keeps the work; `/rewind` (or `Esc` twice) rolls back code, conversation or both; "after two failed corrections run `/clear` and write a better prompt instead of a third". The prompt table also shows a failing-test-first prompt for a bug fix ("write a failing test that reproduces it, then fix it", per the independent reviewer's check on 2026-11-29). Not stated: writing a full test suite first as a general procedure, a rule on batching interacting issues in one message, input/output examples as a general technique | 3.5 |
| D-26 | Claude Code headless mode, CLI reference and GitHub Actions | https://code.claude.com/docs/en/headless ; …/cli-reference ; …/github-actions | consulted 2026-11-29 (verbatim) | `-p`/`--print` runs non-interactively; exit code 0 on success, non-zero on failure; no trust dialog or per-server approval prompt; in a Manual-mode `-p` run a call that needs approval is denied unless a `PermissionRequest` hook or `--permission-prompt-tool` approves it (v2.1.302+ starts `-p` in Manual mode); `dontAsk` denies every call that would prompt; `--output-format` `text` (default) / `json` (result, session ID, metadata, `total_cost_usd` as a client-side estimate) / `stream-json`; `--json-schema` gives validated output in `structured_output` after the workflow (print mode only), used "with `--output-format json`", and the field is absent when no valid structured output is produced; `--bare` skips hooks, skills, commands, subagents, plugins, MCP servers, auto memory and CLAUDE.md, is recommended for scripted and SDK calls "that don't need hooks" and suggested for CI, and "will become the default for `-p` in a future release"; without `--bare`, `-p` loads configuration like an interactive session; GitHub Actions: Claude follows CLAUDE.md guidelines, the review workflow posts inline comments (MCP inline-comment tool named in `--allowedTools`), and skips PRs that already have a Claude comment. Not stated: per-comment de-duplication, or that an independent session should review another session's code | 3.6 |
| D-27 | Strict tool use and Define tools | https://platform.claude.com/docs/en/agents-and-tools/tool-use/strict-tool-use ; …/define-tools ; https://platform.claude.com/docs/en/build-with-claude/structured-outputs | consulted 2026-12-04 | supported types including `null`, optional and union-type limits, `additionalProperties: false`; `strict: true` is what guarantees schema-conforming tool inputs; unsupported JSON Schema keywords in strict mode; refusal and `max_tokens` caveat (stated for structured outputs); `tool_choice` `any`/`tool` restrictions by model and with manual extended thinking (X-08, X-21) | 4.3, 4.4 |
| D-28 | Batch processing; Create a Message Batch; How tool use works; Context windows | https://platform.claude.com/docs/en/build-with-claude/batch-processing ; https://platform.claude.com/docs/en/api/creating-message-batches ; https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works ; https://platform.claude.com/docs/en/build-with-claude/context-windows | consulted 2026-12-05 | All usage at 50 % of standard prices; most batches under 1 hour; results when all finish or after 24 hours; expiry if not complete in 24 hours; slower processing under load; 100,000 requests or 256 MB; results 29 days; `custom_id` `^[a-zA-Z0-9_-]{1,64}$`, unique per batch; results in any order; `succeeded`/`errored`/`canceled`/`expired`, the last three not billed; `params` validated asynchronously; `stream`, `speed`, `fallbacks`, `max_tokens: 0` rejected; tool use and multi-turn history batchable; `pause_turn`; client tools run by the application; input over the context window is a 400 `invalid_request_error`. Not executed against the API; batch not eligible for zero data retention (batch processing page) | 4.5 |
| D-29 | Claude Code best practices; Prompting best practices; Context windows; Code Review | https://code.claude.com/docs/en/best-practices ; https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices ; https://platform.claude.com/docs/en/build-with-claude/context-windows ; https://code.claude.com/docs/en/code-review | consulted 2026-12-05 | Fresh-context reviewer and over-reporting caveat; self-check advice and Opus 5 exception; self-correction chain of separate calls; history and kept thinking blocks in later turns, accuracy degrading as tokens grow; managed Code Review with several agents and a verification step, Team and Enterprise (complementary) | 4.6 |
