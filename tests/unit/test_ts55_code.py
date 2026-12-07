"""TS 5.5 executable examples: segments, the gate, cut-offs, routing, the review queue, stratified samples and a four-week run."""
from __future__ import annotations

import contextlib
import io
import math
import sys
from pathlib import Path

import pytest
from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_5_5 import ex1_segments, ex2_calibration, ex3_routing, ex4_sampling, ex5_pipeline, ex6_transfer  # noqa: E402
from ccar_f.ts_5_5.engine import (FIXED, MIN_N, TARGET, above, accuracy, by_segment, by_type, calibrate, choose_threshold,  # noqa: E402
                                  error_estimate, evidence_found, gate, overall_error, reliability, review_batch, risk_table,
                                  route, split, stratified_sample, tally, uniform_sample, wilson)
from ccar_f.ts_5_5.world import Rng, claims_world, generate, tenancy_world  # noqa: E402

MODULES = [ex1_segments, ex2_calibration, ex3_routing, ex4_sampling, ex5_pipeline, ex6_transfer]


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


def valid_set():
    return generate(tenancy_world(), 3000, 0, 11)


def test_wilson_interval_widens_with_fewer_records():
    assert wilson(0, 0) == (0.0, 1.0)
    lo30, _ = wilson(30, 30)
    lo100, _ = wilson(100, 100)
    assert round(lo30, 3) == 0.886 and round(lo100, 3) == 0.963 and lo30 < lo100
    assert round(wilson(139, 150)[0], 3) == 0.873
    assert round(wilson(0, 30)[1], 3) == 0.114   # the error-rate bound quoted on flashcard fc-55-zero


def test_generator_is_deterministic_and_independent_of_the_random_module():
    a, b = generate(tenancy_world(), 50, 1, 5), generate(tenancy_world(), 50, 1, 5)
    assert a == b and generate(tenancy_world(), 50, 1, 6) != a
    r = Rng(3)
    items = list(range(6))
    r.shuffle(items)
    assert sorted(items) == list(range(6))


def test_an_overall_figure_hides_the_weak_segment():
    valid = valid_set()
    assert len(valid) == 3000 and sum(not r.correct for r in valid) == 138 and round(accuracy(valid), 3) == 0.954
    segs = tally(valid, by_segment)
    n, ok = segs[("handwritten_receipt", "paid_on")]
    assert (n, round(ok / n, 3)) == (49, 0.592) and round((n - ok) / 138, 3) == 0.145
    assert round(tally(valid, by_type)["handwritten_receipt"][1] / tally(valid, by_type)["handwritten_receipt"][0], 3) == 0.818
    out = run_main(ex1_segments)
    assert "accuracy 95.4%, 138 wrong" in out and "5 wrong of 11 accepted (45.5%)" in out and "41.7% of all accepted errors" in out


def test_gate_verdicts_distinguish_keep_review_from_need_labels():
    valid = valid_set()
    verdicts = gate(valid, FIXED, TARGET, MIN_N)
    kinds = {k: v[0] for k, v in verdicts.items()}
    assert sorted(k for k, v in kinds.items() if v == "automate") == [
        ("lease", "deposit"), ("lease", "monthly_rent"), ("lease", "start_date"), ("lease", "tenant_name"), ("utility_bill", "account_holder")]
    assert kinds[("handwritten_receipt", "paid_on")] == "keep review"
    assert kinds[("handwritten_receipt", "amount_paid")] == kinds[("handwritten_receipt", "payer")] == "need labels"
    assert kinds[("utility_bill", "amount_due")] == kinds[("utility_bill", "due_date")] == "need labels"
    assert verdicts[("utility_bill", "due_date")][1] == 131 and round(verdicts[("utility_bill", "due_date")][2], 3) == 0.977
    assert round(verdicts[("utility_bill", "due_date")][3], 3) == 0.935
    prod = generate(tenancy_world(), 1500, 1, 101)
    naive = above(prod, FIXED)
    assert len(naive) == 746 and sum(not r.correct for r in naive) == 12
    open_ = {k for k, v in kinds.items() if v == "automate"}
    gated = [r for r in naive if r.segment in open_ and not r.conflict]
    assert len(gated) == 534 and all(r.correct for r in gated)
    out = run_main(ex1_segments)
    assert "534 accepted (35.6%), 0 wrong (0.0%); 966 go to a person" in out and "about 10000 labelled records" in out


def test_reliability_is_not_a_probability_and_differs_by_segment():
    valid = valid_set()
    rows = {band: (n, stated, obs) for band, n, stated, obs in reliability(valid)}
    assert round(rows["0.80-0.90"][1], 2) == 0.85 and round(rows["0.80-0.90"][2], 2) == 0.97   # under-confident
    assert round(rows["0.50-0.80"][2], 2) == 0.14
    seg = [r for r in valid if r.segment == ("handwritten_receipt", "paid_on")]
    top = reliability(seg, edges=(0.5, 0.9, 1.0))[-1]
    assert round(top[2], 2) == 0.94 and round(top[3], 2) == 0.57


def test_cutoffs_per_segment_beat_a_single_cutoff_on_fresh_data():
    valid = valid_set()
    th = calibrate(valid, TARGET, MIN_N)
    assert th[("lease", "deposit")] == 0.52 and th[("handwritten_receipt", "payer")] is None and th[("utility_bill", "due_date")] is None
    prod = generate(tenancy_world(), 3000, 1, 101) + generate(tenancy_world(), 3000, 2, 102)
    per = [r for r in prod if not r.conflict and th[r.segment] is not None and r.conf >= th[r.segment]]
    single = [r for r in prod if not r.conflict and r.conf >= 0.66]
    assert (len(per), sum(not r.correct for r in per)) == (4287, 46)
    assert (len(single), sum(not r.correct for r in single)) == (5809, 129)
    weak = [r for r in single if r.segment == ("handwritten_receipt", "paid_on")]
    assert (len(weak), sum(not r.correct for r in weak)) == (119, 52)
    out = run_main(ex2_calibration)
    assert "5809 (96.8%), wrong 129 (2.2%)" in out and "4287 (71.5%), wrong 46 (1.1%)" in out and "52 wrong" in out


def test_observed_accuracy_rule_opens_segments_the_interval_keeps_closed():
    valid = valid_set()
    loose = calibrate(valid, TARGET, 10, use_interval=False)
    strict = calibrate(valid, TARGET, 10, use_interval=True)
    opened = [k for k in loose if loose[k] is not None and strict[k] is None]
    assert opened == [("handwritten_receipt", "amount_paid"), ("handwritten_receipt", "payer"), ("utility_bill", "amount_due"), ("utility_bill", "due_date")]
    assert sum(t is not None for t in loose.values()) == 9 and sum(t is not None for t in strict.values()) == 5
    assert choose_threshold([], TARGET, 1) is None
    out = run_main(ex2_calibration)
    assert "utility_bill / due_date (cut-off 0.65): 602 accepted on fresh data, 18 wrong (3.0%)" in out


def test_routing_reasons_and_conflicts_ignore_confidence():
    valid = valid_set()
    th = calibrate(valid, TARGET, MIN_N)
    week = generate(tenancy_world(), 1500, 1, 101)
    from collections import Counter
    reasons = Counter(route(r, th) for r in week)
    assert reasons == {"auto": 1074, "no threshold": 396, "conflict": 21, "low confidence": 9}
    conflicts = [r for r in week if r.conflict]
    assert len(conflicts) == 21 and sum(not r.correct for r in conflicts) == 11
    off = sum(not r.correct for r in week if route(r, th, use_conflict=False) == "auto")
    on = sum(not r.correct for r in week if route(r, th) == "auto")
    assert (off, on) == (15, 6)
    sure = [r for r in conflicts if r.conf >= 0.95]
    assert all(route(r, th) == "conflict" for r in sure)
    out = run_main(ex3_routing)
    assert "15 when routing on confidence alone, 6 when a conflict always goes to a person" in out


def test_risk_order_catches_more_errors_under_the_same_capacity_and_does_not_remove_the_backlog():
    valid = valid_set()
    th = calibrate(valid, TARGET, MIN_N)
    table = risk_table(valid)
    days = split(generate(tenancy_world(), 1500, 1, 101), 5)
    results = {}
    for order in ("arrival", "risk"):
        backlog, caught = [], 0
        for day in days:
            routed = [r for r in backlog + day if route(r, th) != "auto"]
            reviewed, backlog = review_batch(routed, routed, ex3_routing.CAPACITY, order, table)
            caught += sum(not r.correct for r in reviewed)
        results[order] = (caught, sum(not r.correct for r in backlog), len(backlog))
    assert results == {"arrival": (33, 14, 126), "risk": (44, 3, 126)}
    out = run_main(ex3_routing)
    assert "errors caught 33, errors still waiting at the end of the week 14" in out and "errors caught 44, errors still waiting at the end of the week 3" in out


def test_exercise_int_2_queue_with_a_waiting_bound():
    """Intermediate 2: rank by risk, but a record that has waited two days is read first."""
    day2 = {"L1": 0.05, "L2": 0.04, "N1": 0.30, "N2": 0.22, "N3": 0.12, "N4": 0.08, "N5": 0.03}
    read2 = sorted(day2, key=lambda k: -day2[k])[:4]
    assert read2 == ["N1", "N2", "N3", "N4"]
    waiting = {"L1": 0.05, "L2": 0.04, "N5": 0.03}
    day3 = {**waiting, "M1": 0.28, "M2": 0.20, "M3": 0.10, "M4": 0.02}
    forced = ["L1", "L2"]
    rest = sorted((k for k in day3 if k not in forced), key=lambda k: -day3[k])
    read3 = forced + rest[:2]
    assert read3 == ["L1", "L2", "M1", "M2"] and sorted(set(day3) - set(read3)) == ["M3", "M4", "N5"]


def test_evidence_check_is_a_whitespace_normalised_substring_test():
    source = "Received from the tenant: 640.00 for the month of March. Signed on 5 March."
    assert evidence_found(source, "Received from the tenant: 640.00")
    assert evidence_found(source, "for the month of  March")
    assert not evidence_found(source, "Signed on 5 April") and not evidence_found(source, "") and not evidence_found(source, "   ")
    out = run_main(ex3_routing)
    assert out.count("quote not in the source") == 2


def test_samples_are_random_inside_strata_and_give_small_segments_a_floor():
    valid = valid_set()
    th = calibrate(valid, TARGET, 10, use_interval=False)
    week = generate(tenancy_world(), 1500, 1, 101)
    auto = [r for r in week if route(r, th) == "auto"]
    assert len(auto) == 1426
    strat = stratified_sample(auto, by_segment, 60, 5, Rng(7))
    counts = tally(strat, by_segment)
    assert len(strat) == 60 and min(n for n, _ in counts.values()) == 5 and counts[("lease", "deposit")][0] == 8
    smallest = ("handwritten_receipt", "amount_paid")
    short_u = sum(sum(r.segment == smallest for r in uniform_sample(auto, 60, Rng(1000 + s))) < 3 for s in range(200))
    short_s = sum(sum(r.segment == smallest for r in stratified_sample(auto, by_segment, 60, 5, Rng(1000 + s))) < 3 for s in range(200))
    assert (short_u, short_s) == (186, 0)
    reviewed = [r for r in week if route(r, th) != "auto"]
    assert round(1 - accuracy(reviewed), 3) == 0.446 and round(1 - accuracy(auto), 3) == 0.014
    est = error_estimate(strat, auto, by_segment)
    assert est[("lease", "deposit")][1:3] == (8, 0) and round(est[("lease", "deposit")][4], 3) == 0.324
    assert round(overall_error(strat, auto, by_segment), 4) == 0.0383
    out = run_main(ex4_sampling)
    assert "186 of 200 draws; stratified: 0 of 200 draws" in out


def test_sample_size_needed_when_no_error_is_found():
    need = {t: next(n for n in range(1, 2000) if wilson(n, n)[0] >= 1 - t) for t in (0.10, 0.05, 0.03)}
    assert need == {0.10: 35, 0.05: 73, 0.03: 125}
    # Intermediate 3: allocation of 60 records over 3 strata, and weeks to reach 73 records
    alloc = {"blood": 25, "urine": 19, "imaging": 16}
    assert sum(alloc.values()) == 60 and [math.ceil(73 / a) for a in alloc.values()] == [3, 4, 5]


def test_a_new_template_is_noticed_by_the_sample_and_cost_the_stream_without_it():
    valid = valid_set()
    out = run_main(ex5_pipeline)
    lines = out.splitlines()
    first = lines[lines.index(next(l for l in lines if l.startswith("== without")))+2:][:4]
    assert [int(l.split()[3]) for l in first] == [6, 13, 63, 57]
    assert "deposit (3 of 19 wrong, lower end 5.5%); errors by template: v2 3" in out
    assert "3 alerts in 3 of 40 healthy weeks" in out   # the false-alarm rate quoted on the page
    with_ = lines[lines.index(next(l for l in lines if l.startswith("== with a")))+2:][:4]
    assert [int(l.split()[3]) for l in with_] == [6, 13, 63, 9] and [int(l.split()[2]) for l in with_] == [426, 409, 423, 633]
    assert valid and tenancy_world(drift=True).drift == (3, "lease", "deposit", 0.55)


def test_transfer_runs_on_the_same_engine():
    world = claims_world()
    valid = generate(world, 3000, 0, 21)
    kinds = {k: v[0] for k, v in gate(valid, FIXED, TARGET, MIN_N).items()}
    assert sorted(k for k, v in kinds.items() if v == "automate") == [("web_form", "defect_class"), ("web_form", "product_code"), ("web_form", "purchase_date")]
    assert kinds[("call_transcript", "purchase_date")] == "keep review"
    out = run_main(ex6_transfer)
    assert "991 of 1500 accepted without a person, 4 wrong" in out and "24 call_transcript / purchase_date records, 13 of them wrong" in out


def test_exercise_arithmetic():
    errors = {"slip_r": 4000 * .01, "slip_d": 4000 * .015, "note_r": 500 * .10, "note_d": 500 * .16, "photo_r": 1500 * .03, "photo_d": 1500 * .07}
    total = sum(errors.values())
    assert round(total) == 380 and round(1 - total / 12000, 3) == 0.968
    assert round(errors["photo_d"] / total, 3) == 0.276 and round(errors["note_d"] / total, 3) == 0.211
    assert round((errors["photo_d"] + errors["note_d"]) / total, 3) == 0.487
    assert math.ceil(100 / 0.6) == 167 and round(167 / 0.04) == 4175
    assert round(wilson(60, 60)[0], 3) == 0.940 and round(wilson(100, 100)[0], 3) == 0.963 and round(wilson(196, 200)[0], 3) == 0.950
    assert round(wilson(137, 140)[0], 3) == 0.939 and round(wilson(392, 400)[0], 3) == 0.961


def test_question_numbers_in_stems_match_the_interval_code():
    # q-0331: 40 clean records leave an error rate up to about 8.8 %, 45 still about 7.9 %, 52 reach the 7 % tolerance, 65 would reach 5.6 %
    assert [round(1 - wilson(n, n)[0], 3) for n in (40, 45, 52, 65)] == [0.088, 0.079, 0.069, 0.056]
    assert min(n for n in range(1, 200) if 1 - wilson(n, n)[0] <= 0.07) == 52
    # q-0326: 4 wrong of 15 puts the lower end of the error interval near 11 %, above a 3 % tolerance
    assert round(1 - wilson(11, 15)[1], 2) == 0.11
    # q-0325: a portal with 30 of 9,000 records gets about a thirtieth of a record from ten volume-based draws
    assert round(10 * 30 / 9000, 3) == 0.033
    # Advanced 2 solution: S-B with 205 labels, 201 correct, S-A with 100 clean labels
    assert round(wilson(201, 205)[0], 3) == 0.951 and round(wilson(100, 100)[0], 3) == 0.963
    assert 80 + 65 * 3 == 275


@pytest.mark.parametrize("module", MODULES)
def test_examples_run_and_are_deterministic(module):
    a = run_main(module)
    assert a and a == run_main(module)


def test_code_is_standard_library_only_and_makes_no_calls():
    import ccar_f.ts_5_5 as pkg
    for f in Path(pkg.__file__).parent.glob("*.py"):
        text = f.read_text(encoding="utf-8")
        for banned in ("import subprocess", "import socket", "urllib", "import requests", "http.client", "os.system", "import random", "anthropic", "open(", "import time", "sleep("):
            assert banned not in text, f"{f.name} uses {banned}"
