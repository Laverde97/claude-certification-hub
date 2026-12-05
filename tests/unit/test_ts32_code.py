"""TS 3.2 executable examples: skill and command registry, frontmatter, context: fork, skill versus CLAUDE.md (teaching model)."""
from __future__ import annotations

import contextlib
import io
import sys

from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_3_2 import ex1_registry, ex2_frontmatter, ex3_fork, ex4_chooser  # noqa: E402
from ccar_f.ts_3_2.chooser import check_personal_variant, choose, suggest_name  # noqa: E402
from ccar_f.ts_3_2.fixtures import BAD_SKILLS, CONTEXT_LIMIT, HISTORY_WORDS, INSTRUCTIONS, WORLD  # noqa: E402
from ccar_f.ts_3_2.fork import SKILLS, run, turns_until_full  # noqa: E402
from ccar_f.ts_3_2.frontmatter import split_frontmatter, substitute, tool_decision, validate  # noqa: E402
from ccar_f.ts_3_2.registry import classify, context_words, load, resolve  # noqa: E402

EXAMPLES = [ex1_registry, ex2_frontmatter, ex3_fork, ex4_chooser]


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


def winners():
    return resolve(load(WORLD))


def test_paths_are_classified_by_location_and_kind():
    assert classify(".claude/skills/review/SKILL.md") == ("review", "skill", "project", False)
    assert classify("~/.claude/skills/review/SKILL.md") == ("review", "skill", "personal", False)
    assert classify(".claude/commands/deploy-notes.md") == ("deploy-notes", "command", "project", False)
    assert classify("~/.claude/commands/standup.md") == ("standup", "command", "personal", True)   # guide's statement only
    assert classify("<plugin:acme-tools>/skills/lint/SKILL.md")[0] == "acme-tools:lint"
    assert classify("README.md") is None


def test_enterprise_beats_personal_beats_project_and_skills_beat_commands():
    r = winners()
    assert r["security-baseline"].winner.scope == "enterprise" and [e.scope for e, _ in r["security-baseline"].shadowed] == ["project"]
    assert r["review"].winner.scope == "personal" and r["review"].shadowed[0][0].scope == "project"
    assert r["fix-issue"].winner.kind == "skill" and r["fix-issue"].shadowed[0][0].kind == "command"
    assert r["deploy-notes"].winner.kind == "command"             # the older format keeps working when no skill has its name


def test_a_plugin_skill_is_namespaced_so_it_never_collides():
    assert "acme-tools:lint" in winners() and "lint" not in winners()


def test_project_against_personal_command_is_ambiguous_because_nothing_documents_it():
    res = winners()["standup"]
    assert res.winner is None and len(res.ambiguous) == 2


def test_sharing_follows_the_location():
    from ccar_f.ts_3_2.registry import shared_with_team
    r = winners()
    assert shared_with_team(r["audit-codebase"].winner) and not shared_with_team(r["review"].winner)


def test_descriptions_are_the_only_always_loaded_words():
    always, on_use = context_words(winners())
    assert (always, on_use) == (43, 64) and always < on_use * 2


def test_frontmatter_parses_scalars_and_lists():
    fields, body, problems = split_frontmatter(WORLD[".claude/skills/fix-issue/SKILL.md"])
    assert problems == [] and fields["allowed-tools"] == ["Read", "Edit", "Bash"] and fields["argument-hint"] == "[issue-number]"
    assert body.startswith("Fix issue $ARGUMENTS")
    assert split_frontmatter("no frontmatter\n")[0] == {}
    assert split_frontmatter("---\ndescription: x\n")[2][0].level == "error"


def test_validator_findings():
    def lint(path):
        text = WORLD.get(path) or BAD_SKILLS[path]
        fields, body, _ = split_frontmatter(text)
        return {(i.level, i.field) for i in validate(fields, body, classify(path)[1])}
    assert ("error", "allowed_tools") in lint(".claude/skills/typo/SKILL.md")
    assert ("warning", "agent") in lint(".claude/skills/orphan-agent/SKILL.md")
    assert ("warning", "argument-hint") in lint(".claude/skills/hint-without-use/SKILL.md")
    assert ("warning", "argument-hint") in lint(".claude/skills/silent-arguments/SKILL.md")
    assert ("warning", "description") in lint(".claude/skills/no-description/SKILL.md")
    assert ("warning", "context") in lint(".claude/skills/fork-needs-chat/SKILL.md")
    assert ("warning", "name") in lint(".claude/commands/triage.md")
    assert not [x for x in lint(".claude/skills/audit-codebase/SKILL.md") if x[0] != "info"]
    assert ("info", "allowed-tools") in lint(".claude/skills/fix-issue/SKILL.md")


def test_arguments_are_substituted_and_missing_ones_are_reported():
    assert substitute("Fix $ARGUMENTS.", "4821") == ("Fix 4821.", [])
    assert substitute("Audit $0 and $1", "a b c") == ("Audit a and b", [])
    assert substitute("Audit $0 and $1", "a") == ("Audit a and $1", ["$1"])
    assert substitute("Fix $ARGUMENTS.", "")[1] == ["$ARGUMENTS"]


def test_allowed_tools_pre_approves_in_the_docs_reading_and_restricts_in_the_guide_reading():
    fields = split_frontmatter(WORLD[".claude/skills/fix-issue/SKILL.md"])[0]
    assert tool_decision(fields, "Edit", "guide") == "allowed" and tool_decision(fields, "Write", "guide") == "blocked"
    assert tool_decision(fields, "Write", "docs").startswith("ask")                       # not restricted: permission settings decide
    assert tool_decision(fields, "Edit", "docs") == "allowed without a prompt"
    assert tool_decision(fields, "Bash", "docs", frozenset({"Bash"})) == "denied"          # permission rules restrict
    assert tool_decision(dict(fields, **{"disallowed-tools": ["Write"]}), "Write", "docs") == "denied"
    assert tool_decision({}, "Write", "guide") == "ask"                                    # no allowed-tools: nothing is restricted


def test_fork_keeps_verbose_output_out_of_the_main_context():
    a, b = run(SKILLS["audit-codebase"], HISTORY_WORDS, False), run(SKILLS["audit-codebase"], HISTORY_WORDS, True)
    assert (a.main_after, b.main_after) == (10580, 2624) and b.subagent_context == 8180
    assert a.added_to_main - b.added_to_main == 7956 and not b.subagent_saw_history and a.subagent_saw_history
    assert turns_until_full(a.main_after, CONTEXT_LIMIT) == 0 and turns_until_full(b.main_after, CONTEXT_LIMIT) == 18


def test_fork_is_isolation_and_not_a_saving():
    skill = SKILLS["audit-codebase"]
    assert run(skill, HISTORY_WORDS, True).subagent_context == run(skill, HISTORY_WORDS, False).main_after - HISTORY_WORDS


def test_fork_hurts_when_the_skill_needs_the_conversation():
    skill = SKILLS["explain-last-failure"]
    assert skill.needs_history and run(skill, HISTORY_WORDS, True).warnings and not run(skill, HISTORY_WORDS, False).warnings
    assert not SKILLS["audit-codebase"].needs_history and not run(SKILLS["audit-codebase"], HISTORY_WORDS, True).warnings


def test_three_audits():
    for fork, expected in ((False, 26940), (True, 3072)):
        words = HISTORY_WORDS
        for _ in range(3):
            words = run(SKILLS["audit-codebase"], words, fork).main_after
        assert words == expected


def test_chooser():
    choices = {i["id"]: choose(i) for i in INSTRUCTIONS}
    assert choices["naming"].where.startswith("CLAUDE.md") and choices["release"].where.startswith("skill in .claude/skills")
    assert choices["my-notes"].where.startswith("personal skill") and choices["migrations"].where.startswith("both")
    assert choices["mood"].where == "nowhere"
    assert sum(c.always_words for c in choices.values()) == 56 and sum(i["words"] for i in INSTRUCTIONS) == 506


def test_personal_variant_check():
    entries = load(WORLD)
    only = lambda n: [e for e in entries if not (e.scope == "personal" and e.name == n)]  # noqa: E731
    assert not check_personal_variant("review", only("review"))["ok"] and "for you only" in check_personal_variant("review", only("review"))["verdict"]
    assert check_personal_variant("security-baseline", entries)["verdict"].startswith("never runs")
    assert check_personal_variant("release-checklist", entries)["ok"]
    assert suggest_name("review", entries) == "review-mine"
    assert check_personal_variant("review-mine", entries)["ok"]


def test_every_example_runs_and_is_deterministic():
    for module in EXAMPLES:
        assert run_main(module) == run_main(module) and run_main(module).strip()


def test_claims_of_the_exercise_solutions_hold():
    out = run_main(ex2_frontmatter)
    assert "/fix-issue -> not run: arguments needed, hint shown: [issue-number]" in out
    assert "Write    blocked                    ask (the permission settings decide)" in out
    assert "Bash     denied                     denied" in out
    assert "AMBIGUOUS between" in run_main(ex1_registry)
    assert "the fork keeps 7956 words out of the main context" in run_main(ex3_fork)


def test_the_frontmatter_of_exercise_int_2_lints_clean_and_denies_bash():
    text = ("---\ndescription: Draft a changelog entry for one merged pull request\nargument-hint: [pr-number]\n"
            "allowed-tools: Read, Grep, Edit\ndisallowed-tools: Bash\n---\nDraft a changelog entry for pull request $ARGUMENTS and add it to CHANGELOG.md.\n")
    fields, body, problems = split_frontmatter(text)
    assert problems == [] and not [i for i in validate(fields, body, "skill") if i.level != "info"]
    assert tool_decision(fields, "Bash", "docs") == "denied" and tool_decision(fields, "Edit", "docs") == "allowed without a prompt"
    assert tool_decision(fields, "Bash", "guide") == "blocked"


def test_input_with_no_placeholder_is_appended_and_never_dropped():
    text, missing = substitute("Check the whole repository.\n", "src/api")
    assert text == "Check the whole repository.\nARGUMENTS: src/api\n" and missing == []
    assert substitute("Check the whole repository.\n", "") == ("Check the whole repository.\n", [])
    assert "ARGUMENTS: src/api" in run_main(ex2_frontmatter)


def test_tool_lists_split_on_commas_and_on_spaces_outside_parentheses():
    from ccar_f.ts_3_2.frontmatter import split_tools
    assert split_tools("Read, Grep") == ["Read", "Grep"]
    assert split_tools("Bash(git add *) Bash(git commit *)") == ["Bash(git add *)", "Bash(git commit *)"]
    assert split_tools("Read Grep, Edit") == ["Read", "Grep", "Edit"]


def test_hint_without_placeholder_lint_does_not_claim_the_input_is_lost():
    fields, body, _ = split_frontmatter(BAD_SKILLS[".claude/skills/hint-without-use/SKILL.md"])
    msg = [i.message for i in validate(fields, body) if i.field == "argument-hint"][0]
    assert "never used" not in msg and "appended" in msg
