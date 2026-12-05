"""TS 3.4 executable examples: task classifier, rework cost model, context-budget simulator, combined workflow (teaching model)."""
from __future__ import annotations

import contextlib
import io
import sys

import pytest
from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_3_4 import ex1_classify, ex2_rework, ex3_context, ex4_workflow  # noqa: E402
from ccar_f.ts_3_4.classify import PLAN_THRESHOLD, classify  # noqa: E402
from ccar_f.ts_3_4.context import run, subagent_own_context  # noqa: E402
from ccar_f.ts_3_4.cost import break_even, compare, direct_cost, plan_cost, wasted_files  # noqa: E402
from ccar_f.ts_3_4.fixtures import REQUESTS, TASKS, WINDOW_TOKENS  # noqa: E402
from ccar_f.ts_3_4.workflow import MAX_FILES_PER_STEP, PlanModeSession, execute, explore, make_plan, step_request  # noqa: E402

EXAMPLES = [ex1_classify, ex2_rework, ex3_context, ex4_workflow]
BY_ID = {r["id"]: r for r in REQUESTS}


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


def req(files=1, approaches=1, architectural=False, scope_clear=True, stack_trace=False):
    return {"id": "x", "files": files, "approaches": approaches, "architectural": architectural, "scope_clear": scope_clear,
            "stack_trace": stack_trace}


# ---- classifier -------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("rid,rec", [("r1", "direct execution"), ("r2", "direct execution"), ("r3", "direct execution"),
                                      ("r4", "plan mode"), ("r5", "plan mode"), ("r6", "plan mode"), ("r7", "plan mode"),
                                      ("r8", "direct execution"), ("r9", "plan mode")])
def test_example_requests(rid, rec):
    assert classify(BY_ID[rid]).recommendation == rec


def test_scores_match_the_prose():
    assert [classify(r).score for r in REQUESTS] == [-2, 0, 1, 4, 6, 7, 4, 2, 3]


def test_each_guide_signal_alone():
    assert classify(req(files=45)).recommendation == "direct execution"                # size alone never triggers plan mode
    assert classify(req(files=45, approaches=2)).recommendation == "plan mode"         # size plus a choice does
    assert classify(req(files=45, scope_clear=False)).recommendation == "plan mode"    # size plus unclear scope does
    assert classify(req(approaches=2)).recommendation == "direct execution"            # one signal of two points does not reach 3
    assert classify(req(approaches=2, scope_clear=False)).recommendation == "plan mode"
    assert classify(req(architectural=True, scope_clear=False)).recommendation == "plan mode"
    assert classify(req()).recommendation == "direct execution"


def test_a_stack_trace_lowers_the_score_but_does_not_override_several_other_signals():
    assert classify(req(stack_trace=True)).score == classify(req()).score - 2
    assert classify(req(files=45, approaches=2, stack_trace=True)).recommendation == "direct execution"
    assert classify(req(files=45, approaches=2, scope_clear=False, stack_trace=True)).recommendation == "plan mode"   # r9
    assert classify(req(files=3, approaches=2, stack_trace=True)).recommendation == "direct execution"


def test_reasons_name_every_signal_that_fired():
    v = classify(BY_ID["r5"])
    assert len(v.reasons) == 4 and any("architectural" in r for r in v.reasons) and PLAN_THRESHOLD == 3


# ---- rework cost model ------------------------------------------------------------------------------------------------------
def test_example_2_numbers():
    c = {t[0]: compare(t[0], t[2], t[3]) for t in TASKS}
    assert (c["t4"].direct, c["t4"].plan, c["t4"].cheaper, c["t4"].break_even) == (60.0, 58.0, "plan", 0.43)
    assert (c["t5"].direct, c["t5"].plan, c["t5"].cheaper) == (176.0, 148.0, "plan")
    assert all(c[k].cheaper == "direct" for k in ("t1", "t2", "t3"))
    assert wasted_files(45) == 15 and plan_cost(45) == 58.0


def test_planning_never_pays_for_a_small_change_even_when_the_first_approach_is_surely_wrong():
    for files in (1, 2, 3):
        assert break_even(files) > 1
        assert direct_cost(files, 1.0) < plan_cost(files)


def test_the_migration_flips_between_a_chance_of_0_4_and_0_5():
    assert direct_cost(45, 0.4) < plan_cost(45) < direct_cost(45, 0.5)


def test_with_no_chance_of_a_wrong_approach_direct_is_always_cheaper():
    for _, _, files, _ in [(0, 0, t[2], 0) for t in TASKS]:
        assert direct_cost(files, 0.0) < plan_cost(files)


# ---- context budget ---------------------------------------------------------------------------------------------------------
def test_inline_discovery_exhausts_the_main_context_in_implementation():
    steps = run(False)
    assert [s.status for s in steps] == ["ok", "ok", "exhausted"] and steps[-1].total == 128_000 > WINDOW_TOKENS


def test_delegated_discovery_finishes_with_room_to_spare():
    steps = run(True)
    assert len(steps) == 4 and all(s.status == "ok" for s in steps) and steps[-1].total == 62_000
    assert steps[0].added == 3_000


def test_the_subagent_reads_everything_in_its_own_context():
    used, status = subagent_own_context()
    assert (used, status) == (84_500, "ok")
    assert used > run(True)[0].added * 20


def test_a_summary_that_is_a_dump_defeats_the_delegation():
    steps = run(True, summary_tokens=60_000)
    assert steps[-1].status == "exhausted"


# ---- workflow ---------------------------------------------------------------------------------------------------------------
def test_plan_mode_allows_reading_exploring_and_planning_but_denies_edits_until_approval():
    s = PlanModeSession()
    assert [s.act(a, "x") for a in ("read", "shell-explore", "write-plan")] == ["allowed"] * 3
    assert s.act("edit", "a.py") == "denied"
    s.approve()
    assert s.act("edit", "a.py") == "allowed"
    with pytest.raises(ValueError):
        s.act("deploy", "x")


def test_explore_checks_thoroughness_and_returns_a_summary_not_the_files():
    s = explore("quick")
    assert s.files == 47 and s.tokens == 2_500
    with pytest.raises(ValueError):
        explore("exhaustive")


def test_the_plan_covers_every_file_in_small_steps_and_each_step_is_direct_execution():
    s = explore("medium")
    plan = make_plan(s)
    assert sum(p.files for p in plan) == s.files == 47 and max(p.files for p in plan) <= MAX_FILES_PER_STEP and len(plan) == 9
    sess = PlanModeSession(plan=plan)
    sess.approve()
    assert {rec for _, rec in execute(sess)} == {"direct execution"}


def test_the_whole_migration_is_plan_mode_but_each_step_is_not():
    s = explore("medium")
    whole = {"id": "m", "files": s.files, "approaches": 2, "architectural": False, "scope_clear": True, "stack_trace": False}
    assert classify(whole).recommendation == "plan mode"
    assert all(classify(step_request(p)).recommendation == "direct execution" for p in make_plan(s))


@pytest.mark.parametrize("module", EXAMPLES, ids=lambda m: m.__name__.split(".")[-1])
def test_examples_run_and_are_deterministic(module):
    first = run_main(module)
    assert first and first == run_main(module)


# ---- claims made by the exercise solutions (added with the pages; see 04-practice) ------------------------------------------
def test_exercise_basic_1_four_requests():
    assert classify(req(files=1, stack_trace=True)).recommendation == "direct execution"                       # 1
    assert classify(req(files=52, approaches=2)).recommendation == "plan mode"                                 # 2
    assert classify(req(files=1)).recommendation == "direct execution"                                         # 3
    assert classify(req(files=5, approaches=2, architectural=True)).recommendation == "plan mode"              # 4


def test_exercise_basic_2_plan_mode_actions():
    s = PlanModeSession()
    assert [s.act("read", "a.py"), s.act("shell-explore", "grep -rn old_logger"), s.act("edit", "a.py"), s.act("write-plan", "plan")] == [
        "allowed", "allowed", "denied", "allowed"]


def test_exercise_int_1_thirty_file_migration():
    assert wasted_files(30) == 10
    assert direct_cost(30, 0.5) == 40.0 and plan_cost(30) == 40.0 and break_even(30) == 0.5
    assert direct_cost(30, 0.7) == 44.0 and direct_cost(30, 0.7) > plan_cost(30)


def test_exercise_int_2_context_budget():
    phases = [("discovery", 60_000), ("design", 10_000), ("implementation", 25_000)]
    inline = run(False, phases=phases)
    assert [s.total for s in inline] == [66_000, 76_000, 101_000] and inline[-1].status == "exhausted"
    delegated = run(True, phases=phases)
    assert [s.total for s in delegated] == [9_000, 19_000, 44_000] and delegated[-1].status == "ok" and WINDOW_TOKENS - delegated[-1].total == 56_000


def test_exercise_int_3_workflow_choices():
    assert classify(req(files=80, approaches=2)).recommendation == "plan mode"
    assert classify(req(files=1, stack_trace=True)).recommendation == "direct execution"


def test_exercise_adv_1_a_ten_file_policy_fails_both_ways():
    assert classify(req(files=1)).recommendation == "direct execution"                                         # a typo fix
    four = req(files=4, approaches=2, architectural=True)                                                      # under ten files, still a plan
    assert four["files"] <= 10 and classify(four).recommendation == "plan mode"
    mechanical = req(files=15)                                                                                 # over ten files, one approach
    assert classify(mechanical).score == 2 and classify(mechanical).recommendation == "direct execution"


def test_example_prose_claims():
    assert classify(BY_ID["r3"]).score == 1 and classify(BY_ID["r7"]).score == 4 and classify(BY_ID["r5"]).score == 6
    assert direct_cost(45, 0.4) == 57.0 and plan_cost(45) == 58.0 and break_even(120) == 0.35
    assert run(True)[0].added == 3_000 and run(True)[-1].total == 62_000
