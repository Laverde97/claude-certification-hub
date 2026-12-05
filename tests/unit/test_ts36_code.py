"""TS 3.6 executable examples: mock `claude -p` runner, structured findings, de-duplication, independent review, test generation (teaching model)."""
from __future__ import annotations

import contextlib
import io
import sys

import pytest
from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_3_6 import ex1_runner, ex2_findings, ex3_dedupe, ex4_isolation  # noqa: E402
from ccar_f.ts_3_6.dedupe import COMMITS, review as dedupe_review, simulate  # noqa: E402
from ccar_f.ts_3_6.findings import NoStructuredOutput, cli_output, to_comments, validate  # noqa: E402
from ccar_f.ts_3_6.fixtures import BAD_FINDINGS, DIFF_LINES, FINDINGS_SCHEMA, GOOD_FINDINGS, PROSE_ONLY  # noqa: E402
from ccar_f.ts_3_6.isolation import DEFECTS, generate, review, standards_reach_the_run  # noqa: E402
from ccar_f.ts_3_6.runner import JOB, RunConfig, json_output, run  # noqa: E402

EXAMPLES_MODULES = [ex1_runner, ex2_findings, ex3_dedupe, ex4_isolation]


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


# ---- Example 1: the runner ----------------------------------------------------------------------------------------------
def test_an_interactive_run_with_nobody_at_the_terminal_hangs_at_the_first_approval():
    r = run(RunConfig())
    assert r.status == "hung" and r.exit_code is None
    assert r.done == ["orders/refund.py"] and r.denied == []


def test_an_interactive_run_with_a_person_completes():
    r = run(RunConfig(person_at_terminal=True))
    assert (r.status, r.exit_code, len(r.done), r.denied) == ("completed", 0, 3, [])


def test_print_mode_never_hangs_and_denies_what_nobody_approves():
    r = run(RunConfig(print_mode=True))
    assert (r.status, r.exit_code) == ("completed", 0)
    assert r.denied == ["run the unit tests", "post the findings"]
    assert "could not run" in r.result_text


def test_a_hook_or_allowed_tools_lets_a_call_through_in_print_mode():
    assert run(RunConfig(print_mode=True, hook_approves=("Bash", "mcp__inline_comment"))).denied == []
    r = run(RunConfig(print_mode=True, allowed_tools=("mcp__inline_comment",)))
    assert r.denied == ["run the unit tests"] and "post the findings" in r.done


def test_dontask_denies_every_call_that_would_prompt():
    r = run(RunConfig(print_mode=True, permission_mode="dontAsk"))
    assert len(r.denied) == 2 and r.done == ["orders/refund.py"]


def test_a_failing_step_gives_a_non_zero_exit_code():
    r = run(RunConfig(print_mode=True, hook_approves=("Bash", "mcp__inline_comment"), fail_at="post the findings"))
    assert (r.status, r.exit_code) == ("failed", 1)


def test_the_json_of_a_denied_run_has_no_error_flag_so_the_result_must_be_read():
    out = json_output(run(RunConfig(print_mode=True)))
    assert out["is_error"] is False and {"result", "session_id"} <= set(out)


def test_the_job_has_one_step_that_needs_no_approval():
    assert [s.needs_approval for s in JOB] == [False, True, True]


# ---- Example 2: findings ------------------------------------------------------------------------------------------------
def test_valid_findings_pass_the_schema_and_arrive_in_structured_output():
    assert validate(GOOD_FINDINGS, FINDINGS_SCHEMA) == []
    out = cli_output(GOOD_FINDINGS, FINDINGS_SCHEMA)
    assert out["structured_output"] == GOOD_FINDINGS


def test_findings_on_changed_lines_become_inline_payloads_and_the_rest_a_summary():
    p = to_comments(cli_output(GOOD_FINDINGS, FINDINGS_SCHEMA), DIFF_LINES)
    assert [(c["path"], c["line"], c["side"]) for c in p.inline] == [("orders/refund.py", 12, "RIGHT"), ("orders/export.py", 6, "RIGHT"), ("orders/refund.py", 20, "RIGHT")]
    assert len(p.summary) == 1 and p.summary[0].startswith("orders/export.py:2 ")
    assert all(c["body"].startswith("[") for c in p.inline)


def test_invalid_findings_leave_structured_output_absent_and_the_pipeline_stops():
    errs = validate(BAD_FINDINGS, FINDINGS_SCHEMA)
    assert len(errs) == 2 and any("severity" in e for e in errs) and any("'line'" in e for e in errs)
    out = cli_output(BAD_FINDINGS, FINDINGS_SCHEMA)
    assert "structured_output" not in out
    with pytest.raises(NoStructuredOutput):
        to_comments(out, DIFF_LINES)


def test_prose_is_never_parsed_for_findings():
    out = cli_output(PROSE_ONLY, FINDINGS_SCHEMA)
    assert out["result"] == PROSE_ONLY and "structured_output" not in out
    with pytest.raises(NoStructuredOutput):
        to_comments(out, DIFF_LINES)


def test_the_validator_rejects_a_boolean_where_an_integer_is_required():
    bad = {"findings": [{"id": "abc", "path": "p", "line": True, "severity": "low", "body": "a long enough body"}]}
    assert validate(bad, FINDINGS_SCHEMA)


# ---- Example 3: de-duplication ------------------------------------------------------------------------------------------
def test_without_prior_findings_every_run_reposts_what_it_sees():
    t = simulate("none")
    assert (t.total, t.duplicates, t.reminders) == (9, 4, 0)


def test_a_poster_that_compares_line_numbers_misses_an_issue_that_moved():
    t = simulate("line")
    assert (t.total, t.duplicates) == (6, 1)
    assert ("commit 2", "export-null", 9) in t.posted


def test_prior_findings_in_context_give_no_duplicates_and_one_reminder_per_open_issue():
    t = simulate("prior")
    assert (t.total, t.duplicates, t.reminders) == (5, 0, 4)
    assert [fp for _, fp, _ in t.posted] == ["refund-rounding", "export-null", "refund-auth", "export-path", "refund-currency"]


def test_a_fixed_issue_is_not_reported_and_a_moved_one_is_still_recognised():
    first = dedupe_review(COMMITS[0][1], None)
    second = {f.fp: f for f in dedupe_review(COMMITS[1][1], first)}
    assert "refund-rounding" not in second
    assert second["export-null"].status == "unaddressed" and second["export-null"].line == 9
    assert second["export-path"].status == "new"


# ---- Example 4: independent review and test generation ----------------------------------------------------------------------
def test_self_review_misses_the_defects_its_own_assumptions_justify():
    found = review(shares_context=True, ticket_in_prompt=False)
    assert sorted(found) == ["notify-missing", "range-end", "status-typo"]
    assert len(DEFECTS) == 7


def test_an_independent_instance_finds_more_but_misses_what_only_the_ticket_says():
    assert len(review(False, False)) == 6 and "notify-missing" not in review(False, False)
    assert len(review(False, True)) == 7


@pytest.mark.parametrize("existing,standards,proposed,dup,low,new,hand", [
    (False, False, 12, 4, 3, 5, 12),
    (True, False, 8, 0, 3, 5, 8),
    (True, True, 5, 0, 0, 5, 0),
])
def test_existing_tests_and_standards_remove_duplicates_and_low_value_tests(existing, standards, proposed, dup, low, new, hand):
    g = generate(existing, standards)
    assert (len(g.proposed), g.duplicates, g.low_value, g.valuable_new, g.hand_built_setup) == (proposed, dup, low, new, hand)


def test_bare_skips_the_standards_unless_they_are_passed_explicitly():
    assert standards_reach_the_run(False, False) is True
    assert standards_reach_the_run(True, False) is False
    assert standards_reach_the_run(True, True) is True


# ---- all examples run offline and deterministically ---------------------------------------------------------------------------
@pytest.mark.parametrize("module", EXAMPLES_MODULES)
def test_examples_are_deterministic(module):
    assert run_main(module) == run_main(module) != ""


def test_the_examples_never_touch_the_network_or_a_process():
    import inspect
    import ccar_f.ts_3_6 as pkg
    from pathlib import Path
    for f in Path(pkg.__file__).parent.glob("*.py"):
        text = f.read_text(encoding="utf-8")
        for banned in ("subprocess", "socket", "urllib", "requests", "http.client", "os.system"):
            assert banned not in text, f"{f.name} uses {banned}"


# ---- claims made by the exercise solutions ---------------------------------------------------------------------------------
def test_exercise_basic_1_four_configurations():
    outcomes = [run(RunConfig()), run(RunConfig(print_mode=True)), run(RunConfig(print_mode=True, hook_approves=("Bash", "mcp__inline_comment"))), run(RunConfig(print_mode=True, permission_mode="dontAsk"))]
    assert [(r.status, len(r.denied), r.exit_code) for r in outcomes] == [("hung", 0, None), ("completed", 2, 0), ("completed", 0, 0), ("completed", 2, 0)]


def test_exercise_basic_2_the_three_cases():
    good = to_comments(cli_output(GOOD_FINDINGS, FINDINGS_SCHEMA), DIFF_LINES)
    assert len(good.inline) == 3 and len(good.summary) == 1 and good.summary[0].startswith("orders/export.py:2")
    assert len(validate(BAD_FINDINGS, FINDINGS_SCHEMA)) == 2
    for produced in (BAD_FINDINGS, PROSE_ONLY):
        with pytest.raises(NoStructuredOutput):
            to_comments(cli_output(produced, FINDINGS_SCHEMA), DIFF_LINES)


def test_exercise_int_1_a_finding_that_does_not_move_is_not_duplicated_by_the_line_check(monkeypatch):
    import ccar_f.ts_3_6.dedupe as d
    moved = [(n, [(i, 6 if (i.fp == "export-null" and n == "commit 2") else line) for i, line in present]) for n, present in d.COMMITS]
    monkeypatch.setattr(d, "COMMITS", moved)
    t = d.simulate("line")
    assert t.duplicates == 0 and t.total == 5


def test_exercise_int_3_bare_without_standards_gives_the_second_row():
    assert standards_reach_the_run(True, False) is False
    g = generate(existing_in_context=True, standards_loaded=standards_reach_the_run(True, False))
    assert (len(g.proposed), g.low_value, g.hand_built_setup) == (8, 3, 8)


def test_exercise_adv_1_the_schema_rejects_a_finding_without_severity_or_line():
    base = {"id": "abc", "path": "p.py", "line": 3, "severity": "low", "body": "a long enough body"}
    for missing in ("severity", "line"):
        bad = {"findings": [{k: v for k, v in base.items() if k != missing}]}
        assert validate(bad, FINDINGS_SCHEMA)
    assert validate({"findings": [base]}, FINDINGS_SCHEMA) == []


def test_exercise_adv_2_the_symptoms_have_the_causes_stated():
    assert run(RunConfig()).status == "hung"
    assert run(RunConfig(print_mode=True)).status == "completed" and run(RunConfig(print_mode=True)).denied
    assert simulate("none").duplicates == 4
    assert len(review(True, False)) == 3 and len(DEFECTS) - len(review(True, False)) == 4


def test_cli_output_carries_the_documented_json_keys_of_the_model():
    assert {"result", "session_id", "is_error", "total_cost_usd"} <= set(cli_output(GOOD_FINDINGS, FINDINGS_SCHEMA))


def test_without_prior_findings_every_commit_2_finding_is_new():
    assert {f.status for f in dedupe_review(COMMITS[1][1], None)} == {"new"}
    assert "the same commit 2 with no prior findings" in run_main(ex3_dedupe)
