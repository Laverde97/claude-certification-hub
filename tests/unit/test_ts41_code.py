"""TS 4.1 executable examples: mock reviewer under three prompts, trust model, category triage, severity classifiers (teaching model)."""
from __future__ import annotations

import contextlib
import io
import sys

import pytest
from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_4_1 import ex1_prompts, ex2_trust, ex3_triage, ex4_severity  # noqa: E402
from ccar_f.ts_4_1.fixtures import CASES  # noqa: E402
from ccar_f.ts_4_1.reviewer import comment_cases, mean_confidence, score  # noqa: E402
from ccar_f.ts_4_1.severity import FINDINGS, across_runs, anchor_lines, between_classifiers, classify, with_rubric  # noqa: E402
from ccar_f.ts_4_1.triage import DISABLE_BELOW, REENABLE_AT, STAGES, disabled_forever, never_fixed, run, should_disable, should_reenable  # noqa: E402
from ccar_f.ts_4_1.trust import config, posted, simulate  # noqa: E402

EXAMPLES_MODULES = [ex1_prompts, ex2_trust, ex3_triage, ex4_severity]


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


# ---- Example 1: three prompts --------------------------------------------------------------------------------------------
def test_the_cases_have_the_stated_ground_truth():
    assert len(CASES) == 40 and sum(c.real for c in CASES) == 18
    assert len(comment_cases()) == 20 and sum(c.real for c in comment_cases()) == 8


@pytest.mark.parametrize("mode,flagged,tp,fp,missed,prec,rec", [
    ("vague", 40, 18, 22, 0, 0.45, 1.00),
    ("confidence", 30, 13, 17, 5, 0.43, 0.72),
    ("explicit", 18, 17, 1, 1, 0.94, 0.94),
])
def test_the_three_prompts_have_the_stated_counts(mode, flagged, tp, fp, missed, prec, rec):
    s = score(mode)
    assert (s.flagged, s.true_positives, s.false_positives, s.missed) == (flagged, tp, fp, missed)
    assert (round(s.precision, 2), round(s.recall, 2)) == (prec, rec)


def test_the_confidence_prompt_lowers_volume_without_raising_precision_in_the_comment_category():
    v, c = score("vague", comment_cases()), score("confidence", comment_cases())
    assert (v.flagged, c.flagged) == (20, 15)
    assert round(v.precision, 2) == round(c.precision, 2) == 0.40
    assert score("confidence").precision <= score("vague").precision


def test_confidence_does_not_separate_true_from_false_findings_in_comments():
    cm = comment_cases()
    assert (round(mean_confidence("confidence", cm, True)), round(mean_confidence("confidence", cm, False))) == (88, 87)


def test_the_confidence_prompt_loses_the_five_subtle_real_findings():
    from ccar_f.ts_4_1.reviewer import flags
    lost = sorted(c.cid for c in CASES if c.real and not flags(c, "confidence"))
    assert lost == ["b05", "b06", "c07", "c08", "s04"]


def test_the_threshold_sweep_gains_precision_only_by_collapsing_recall():
    rows = {th: score("confidence", threshold=th) for th in (60, 70, 80, 90)}
    assert [r.flagged for r in rows.values()] == [40, 37, 30, 13]
    assert (round(rows[90].precision, 2), round(rows[90].recall, 2)) == (0.62, 0.44)
    assert round(rows[70].precision, 2) == 0.46 and round(rows[70].recall, 2) == 0.94
    c90 = score("confidence", comment_cases(), threshold=90)
    assert (c90.flagged, round(c90.precision, 2)) == (5, 0.60)


def test_the_explicit_prompt_is_not_an_oracle_and_the_errors_are_marked():
    assert sorted((c.cid, c.hard) for c in CASES if c.hard) == [("c07", "miss"), ("w07", "extra")]
    e = score("explicit", comment_cases())
    assert (e.flagged, e.false_positives, round(e.precision, 2)) == (8, 1, 0.88)


# ---- Example 2: trust -------------------------------------------------------------------------------------------------------
def test_the_accurate_category_is_identical_in_the_three_scenarios():
    for cfg in (config(bug="explicit", security="explicit"), config(comments="vague", bug="explicit", security="explicit")):
        good = [c for c in posted(cfg) if c.category in ("bug", "security")]
        assert len(good) == 10 and all(c.real for c in good)


def test_a_noisy_category_lowers_trust_and_what_is_acted_on():
    a = simulate([config(bug="explicit", security="explicit")] * 6)
    b = simulate([config(comments="vague", bug="explicit", security="explicit")] * 6)
    assert (round(a[0].trust, 2), round(a[-1].trust, 2), round(a[-1].acted_on_bug_security, 1)) == (0.80, 0.99, 9.9)
    assert (round(b[-1].trust, 2), round(b[-1].acted_on_bug_security, 1)) == (0.61, 6.1)
    assert b[0].acted_on_bug_security == a[0].acted_on_bug_security == pytest.approx(8.0)
    assert len(posted(config(comments="vague", bug="explicit", security="explicit"))) == 30


# ---- Example 3: triage -------------------------------------------------------------------------------------------------------
def test_the_stages_and_the_weekly_figures():
    weeks = run()
    assert [(w.posted, w.true_positives) for w in weeks] == [(40, 18), (40, 18), (30, 18), (30, 18), (10, 10), (10, 10), (18, 17), (18, 17)]
    assert [round(w.trust, 2) for w in weeks] == [0.80, 0.62, 0.54, 0.57, 0.58, 0.79, 0.90, 0.92]
    assert [round(w.acted_on, 1) for w in weeks][2:7] == [9.7, 10.2, 5.8, 7.9, 15.2]
    assert round(weeks[0].acted_on, 1) == 14.4 and len(STAGES) == 8


def test_the_pause_costs_real_findings_in_the_week_it_starts():
    weeks = run()
    assert weeks[4].acted_on < weeks[3].acted_on


def test_the_disable_and_reenable_rules():
    assert should_disable(score("vague", comment_cases()).precision) is True
    assert should_reenable("confidence") is False and should_reenable("explicit") is True
    assert (DISABLE_BELOW, REENABLE_AT) == (0.60, 0.80)


def test_repairing_beats_leaving_things_alone_and_disabling_alone_barely_helps():
    total = sum(w.acted_on for w in run())
    stay = sum(w.acted_on for w in never_fixed())
    off = sum(w.acted_on for w in disabled_forever())
    assert (round(total, 1), round(stay, 1), round(off, 1)) == (90.2, 77.4, 77.8)
    assert off - stay < 1 and total > off


# ---- Example 4: severity ---------------------------------------------------------------------------------------------------
def test_adjectives_alone_give_poor_agreement():
    assert between_classifiers(False) == pytest.approx(0.50)
    assert across_runs(False) == pytest.approx(0.75)
    assert with_rubric(False) == pytest.approx(7 / 12)


def test_one_example_per_level_gives_shared_lines_and_better_agreement():
    assert between_classifiers(True) == 1.0
    assert across_runs(True) == pytest.approx(11 / 12)
    assert with_rubric(True) == 1.0
    assert anchor_lines() == (3.5, 6.0, 8.0)


def test_the_residual_flips_are_the_two_findings_just_above_a_line():
    flipped = sorted(f.fid for f in FINDINGS if len({classify(f, "A", r, True) for r in range(3)}) > 1)
    assert flipped == ["f05", "f09"]


# ---- all examples run offline and deterministically ------------------------------------------------------------------------
@pytest.mark.parametrize("module", EXAMPLES_MODULES)
def test_examples_are_deterministic(module):
    assert run_main(module) == run_main(module) != ""


def test_the_examples_never_touch_the_network_or_a_process():
    import ccar_f.ts_4_1 as pkg
    from pathlib import Path
    for f in Path(pkg.__file__).parent.glob("*.py"):
        text = f.read_text(encoding="utf-8")
        for banned in ("subprocess", "socket", "urllib", "requests", "http.client", "os.system", "random"):
            assert banned not in text, f"{f.name} uses {banned}"


# ---- claims made by the exercise solutions -----------------------------------------------------------------------------------
def test_exercise_basic_2_the_three_rows_by_hand():
    assert (18 / 40, 18 / 18) == (0.45, 1.0)
    assert (round(13 / 30, 2), round(13 / 18, 2)) == (0.43, 0.72)
    assert (round(17 / 18, 2), round(17 / 18, 2)) == (0.94, 0.94)
    assert [score(m).false_positives for m in ("vague", "confidence", "explicit")] == [22, 17, 1]


def test_exercise_int_2_the_weekly_numbers_of_a_and_b():
    b = simulate([config(comments="vague", bug="explicit", security="explicit")] * 6)[5]
    c = simulate([config(bug="explicit", security="explicit")] * 6)[5]
    assert (round(b.acted_on_bug_security, 1), round(c.acted_on_bug_security, 1)) == (6.1, 9.9)
    assert sum(1 for x in comment_cases() if x.real) == 8


def test_exercise_int_3_agreement_figures():
    assert (round(between_classifiers(False), 2), between_classifiers(True)) == (0.5, 1.0)
    assert (round(across_runs(False), 2), round(across_runs(True), 2)) == (0.75, 0.92)


def test_exercise_adv_1_the_per_category_precisions_that_justify_the_design():
    from ccar_f.ts_4_1.fixtures import SKIP, REPORT
    assert set(REPORT).isdisjoint(SKIP)
    vague = {cat: [c for c in CASES if c.category == cat] for cat in {c.category for c in CASES}}
    assert all(all(not c.real for c in cs) for cat, cs in vague.items() if cat in SKIP)
    assert all(all(c.real for c in cs) for cat, cs in vague.items() if cat in REPORT)
    assert should_disable(score("vague", comment_cases()).precision)
    assert (score("explicit").flagged, score("explicit").true_positives) == (18, 17)
