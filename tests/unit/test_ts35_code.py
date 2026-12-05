"""TS 3.5 executable examples: examples against prose, test-first loop, interview generator, batching or sequential fixing (teaching model)."""
from __future__ import annotations

import contextlib
import io
import sys

import pytest
from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_3_5 import ex1_examples, ex2_tests, ex3_interview, ex4_batching  # noqa: E402
from ccar_f.ts_3_5 import interview as iv  # noqa: E402
from ccar_f.ts_3_5.fixtures import EASY, EXAMPLES, HELD_OUT, INITIAL, PERF_BUDGET, QUIRK, TARGET  # noqa: E402
from ccar_f.ts_3_5.issues import BY_KEY, ISSUES, Issue, all_at_once, by_cluster, clusters, edges, failing, recommend, sequential, solve  # noqa: E402
from ccar_f.ts_3_5.spec import all_readings, apply, consistent, held_out_accuracy, memoriser, prose_ok  # noqa: E402
from ccar_f.ts_3_5.suite import FIRST_ATTEMPT, SUITE, Counter, migrate_rows, row, run_suite  # noqa: E402
from ccar_f.ts_3_5.testloop import UNKNOWN, apply_patch, prose_messages_loop, report_loop  # noqa: E402

EXAMPLES_MODULES = [ex1_examples, ex2_tests, ex3_interview, ex4_batching]


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


# ---- Example 1: examples against prose -------------------------------------------------------------------------------------
def test_the_prose_fits_every_reading_and_the_readings_disagree_on_unseen_inputs():
    readings = all_readings()
    assert len(readings) == 12 and len(set(readings)) == 12
    assert all(prose_ok(apply(r, i)) for r in readings for i, _ in EXAMPLES)
    assert sum(len({apply(r, h) for r in readings}) > 1 for h in HELD_OUT) == 4
    assert [len({apply(r, h) for r in readings}) for h in HELD_OUT] == [4, 2, 4, 1, 2]
    assert held_out_accuracy(readings, TARGET, HELD_OUT) == 0.57


def test_examples_that_cover_the_open_decisions_collapse_the_readings():
    r = all_readings()
    assert [len(consistent(r, EXAMPLES[:k])) for k in range(5)] == [12, 12, 2, 1, 1]
    assert consistent(r, EXAMPLES) == [TARGET]
    assert held_out_accuracy(consistent(r, EXAMPLES[:3]), TARGET, HELD_OUT) == 1.0
    assert held_out_accuracy(consistent(r, EXAMPLES[:2]), TARGET, HELD_OUT) == 0.9


def test_examples_that_look_alike_remove_nothing():
    r = all_readings()
    assert [len(consistent(r, EASY[:k])) for k in range(5)] == [12] * 5


def test_an_example_that_follows_no_reading_leaves_a_copying_fallback():
    r = all_readings()
    noisy = EXAMPLES + [QUIRK]
    assert consistent(r, noisy) == []
    assert sum(memoriser(noisy, h) == apply(TARGET, h) for h in HELD_OUT) == 0
    assert sum(apply(TARGET, h) == apply(TARGET, h) for h in HELD_OUT) == len(HELD_OUT)
    assert QUIRK[0] not in HELD_OUT


def test_the_fourth_example_adds_nothing_because_the_third_already_decides():
    r = all_readings()
    assert len(consistent(r, EXAMPLES[:3])) == len(consistent(r, EXAMPLES)) == 1


# ---- Example 2: tests first --------------------------------------------------------------------------------------------------
def test_the_suite_has_expected_edge_and_performance_tests_and_the_first_attempt_fails_the_hard_ones():
    results = run_suite(FIRST_ATTEMPT)
    assert len(SUITE) == 8 and {r.kind for r in results} == {"expected", "edge", "performance"}
    assert [r.name for r in results if not r.passed] == ["missing-phone-becomes-null", "missing-balance-becomes-zero", "blank-balance-becomes-zero", "dedupe-within-budget"]
    actual = {r.name: r.actual for r in results if not r.passed}
    assert actual["missing-phone-becomes-null"] == "raises TypeError" and actual["blank-balance-becomes-zero"] == "raises ValueError"
    assert "152,250 comparisons" in actual["dedupe-within-budget"]


def test_the_report_loop_reaches_green_in_two_revisions_and_catches_the_regression():
    loop = report_loop()
    assert [len(r.failing) for r in loop] == [4, 1, 0]
    assert loop[1].failing[0].name == "duplicates-ignore-login-case"


def test_the_prose_messages_loop_needs_six_messages_and_the_regression_appears_after_the_fifth():
    rounds = prose_messages_loop()
    assert [len(r.failing) for r in rounds] == [4, 4, 3, 2, 1, 1, 0]
    assert [r.failing[0].name for r in rounds[4:6]] == ["dedupe-within-budget", "duplicates-ignore-login-case"]


def test_without_the_expected_value_the_patch_guesses_an_empty_string():
    guess, told = dict(FIRST_ATTEMPT), dict(FIRST_ATTEMPT)
    apply_patch(guess, "phone_null", UNKNOWN)
    apply_patch(told, "phone_null", None)
    assert guess["phone_null"] == "empty" and told["phone_null"] == "null"
    assert [r.name for r in run_suite(guess) if not r.passed].count("missing-phone-becomes-null") == 1
    with pytest.raises(ValueError):
        apply_patch(guess, "nothing", None)


def test_the_index_dedupe_stays_inside_the_budget_and_the_scan_does_not():
    from ccar_f.ts_3_5.suite import perf_rows
    done = {**FIRST_ATTEMPT, "dedupe": "index", "dedupe_key": "lower"}
    c = Counter()
    assert len(migrate_rows(perf_rows(), done, c)) == 550 and c.comparisons == 600 <= PERF_BUDGET
    c2 = Counter()
    migrate_rows(perf_rows(), FIRST_ATTEMPT, c2)
    assert c2.comparisons > 20 * PERF_BUDGET


# ---- Example 3: the interview ------------------------------------------------------------------------------------------------
def test_the_interview_skips_what_is_stated_and_orders_by_expected_saving():
    qs = iv.interview(iv.STATED, 0.6)
    assert [c.topic for c, _ in qs] == ["failure-mode", "invalidation", "key", "sharing", "stampede", "visibility"]
    assert all(c.topic != "memory" for c, _ in qs)
    assert [s for _, s in qs] == sorted((s for _, s in qs), reverse=True)


def test_the_answers_change_six_of_seven_decisions():
    assert len(iv.BASELINE) == 7 and len(iv.changed(iv.ANSWERS)) == 6 and "memory" not in iv.changed(iv.ANSWERS)
    after = iv.design_after(iv.ANSWERS)
    assert "event" in after["invalidation"] and "expired entry" in after["failure-mode"] and "tier" in after["key"]
    assert after["memory"] == iv.BASELINE["memory"]
    assert len(iv.spec(iv.ANSWERS)) == 6


def test_a_different_answer_gives_a_different_design():
    other = {**iv.ANSWERS, "invalidation": "b", "failure-mode": "b"}
    assert iv.design_after(other)["invalidation"] == iv.BASELINE["invalidation"] and iv.design_after(other)["failure-mode"] == iv.BASELINE["failure-mode"]
    assert len(iv.changed(other)) == 4


def test_the_interview_pays_for_an_unfamiliar_team_and_not_for_an_experienced_one():
    new, some, many = (iv.worth_it(iv.STATED, p) for p in (0.6, 0.3, 0.1))
    assert new == (24.6, 11.0) and new[0] > new[1]
    assert some[0] > some[1] and len(iv.interview(iv.STATED, 0.3)) == 5
    assert many == (0, 0.0) and iv.interview(iv.STATED, 0.1) == []


def test_exercise_int_3_a_middling_chance():
    qs = iv.interview(iv.STATED, 0.2)
    assert [(c.topic, s) for c, s in qs] == [("failure-mode", 1.8), ("invalidation", 1.6), ("key", 1.6)]
    saving, cost = iv.worth_it(iv.STATED, 0.2)
    assert (saving, cost) == (5.0, 6.5) and saving < cost


# ---- Example 4: batching or sequential ---------------------------------------------------------------------------------------
def test_the_interaction_graph_has_one_edge_and_four_clusters():
    assert edges() == [("A", "B", "retries")]
    assert sorted(map(sorted, clusters())) == [["A", "B"], ["C"], ["D"], ["E"]]
    assert failing(INITIAL) == ["A", "B", "C", "D", "E"]


def test_fixing_the_interacting_pair_one_at_a_time_oscillates():
    out = sequential()
    assert not out.solved and len(out.steps) == 6 and out.regressions == 5 and out.edits == 6 and out.churn == 5
    assert [s.fixed for s in out.steps[:3]] == [["A"], ["B"], ["A"]]
    assert out.steps[0].regressions == [] and out.steps[1].regressions == ["A"] and out.steps[2].regressions == ["B"]


def test_independent_issues_are_fine_one_at_a_time():
    out = sequential([BY_KEY[k] for k in "CDE"])
    assert out.solved and len(out.steps) == 3 and out.regressions == 0 and out.churn == 0 and out.edits == 3


def test_one_message_per_cluster_solves_everything_without_regressions():
    out = by_cluster()
    assert out.solved and len(out.steps) == 4 and out.edits == 5 and out.regressions == 0
    assert out.steps[0].fixed == ["A", "B"] and out.state["retries"] == 3 and out.state["idempotency"] == "on"


def test_everything_in_one_message_gives_the_same_state_in_one_message():
    one, grouped = all_at_once(), by_cluster()
    assert one.solved and len(one.steps) == 1 and one.state == grouped.state and one.edits == grouped.edits == 5


def test_the_recommendation_follows_the_clusters():
    rec = dict((tuple(g), what) for g, what in recommend())
    assert rec[("A", "B")] == "one message for the whole cluster" and rec[("C",)].startswith("its own message")


def test_exercise_adv_1_a_third_issue_that_contradicts_one_of_the_pair():
    f = Issue("F", "Payments above the limit must never be retried", ("retries",), lambda s: s["retries"] == 0)
    issues = ISSUES + [f]
    assert sorted(map(sorted, clusters(issues))) == [["A", "B", "F"], ["C"], ["D"], ["E"]]
    with pytest.raises(ValueError):
        solve(dict(INITIAL), ["A", "B", "F"], issues)
    assert solve(dict(INITIAL), ["A", "F"], issues)["retries"] == 0
    assert not sequential(issues).solved


def test_exercise_basic_2_and_adv_2_claims():
    assert sorted(map(sorted, clusters([BY_KEY["A"], BY_KEY["B"]]))) == [["A", "B"]]
    assert sorted(map(sorted, clusters([BY_KEY["C"], BY_KEY["D"]]))) == [["C"], ["D"]]


# ---- exercise claims: examples -----------------------------------------------------------------------------------------------
def test_exercise_basic_1_and_int_1_pairs_of_examples():
    r = all_readings()
    e1, e2, e3, e4 = EXAMPLES
    assert len(consistent(r, [e1])) == 12 and len(consistent(r, [e1, e2])) == 2 and len(consistent(r, [e2, e3])) == 1
    assert len(consistent(r, [e1, e4])) == 8 and len(consistent(r, [e1, e3])) == 6 and len(consistent(r, [e2, e4])) == 2
    assert [len(consistent(r, p)) for p in ([e1, e2], [e1, e3], [e1, e4], [e2, e3], [e2, e4], [e3, e4])] == [2, 6, 8, 1, 2, 4]


def test_exercise_int_2_a_thousands_separator_crashes_the_finished_script():
    done = {"phone_null": "null", "balance_null": "zero", "balance_blank": "zero", "dedupe": "index", "dedupe_key": "lower"}
    with pytest.raises(ValueError):
        migrate_rows([row(balance="1,250.00")], done, Counter())
    assert migrate_rows([row(balance="1250.00")], done, Counter())[0]["balance_cents"] == 125000
    assert all(r.passed for r in run_suite(done)) and len(run_suite(done)) == 8


@pytest.mark.parametrize("module", EXAMPLES_MODULES, ids=lambda m: m.__name__.split(".")[-1])
def test_examples_run_and_are_deterministic(module):
    first = run_main(module)
    assert first and first == run_main(module)
