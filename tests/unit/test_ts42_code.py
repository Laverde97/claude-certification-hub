"""TS 4.2 executable examples: a mock formatter, ambiguous-case reader, false-positive filter and extractor driven by few-shot examples (teaching model)."""
from __future__ import annotations

import contextlib
import io
import sys

import pytest
from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_4_2 import ex1_format, ex2_ambiguous, ex3_false_positives, ex4_extraction  # noqa: E402
from ccar_f.ts_4_2 import ambiguity as amb  # noqa: E402
from ccar_f.ts_4_2 import extraction as ext  # noqa: E402
from ccar_f.ts_4_2 import formatting as fmt  # noqa: E402
from ccar_f.ts_4_2 import patterns as pat  # noqa: E402

EXAMPLES_MODULES = [ex1_format, ex2_ambiguous, ex3_false_positives, ex4_extraction]
IDS = ("d1", "d2", "d3", "d4")


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


# ---- Example 1: format ---------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("k,rate", [(0, 0.40), (1, 0.80), (2, 0.85), (3, 1.0), (4, 1.0)])
def test_conformance_rises_with_the_number_of_examples(k, rate):
    out = fmt.run_all(fmt.demo_texts(IDS[:k]) if k else ())
    assert len(out) == 60
    assert round(fmt.conformance_rate(out), 2) == rate


def test_no_examples_leave_the_severity_partly_right():
    assert round(fmt.severity_accuracy(fmt.run_all()), 2) == 0.68


def test_a_single_example_anchors_the_severity():
    one = fmt.run_all(fmt.demo_texts(IDS[:1]))
    assert round(fmt.severity_accuracy(one), 2) == 0.13
    assert fmt.severity_accuracy(fmt.run_all(fmt.demo_texts(IDS[:2]))) == 1.0


def test_examples_that_disagree_give_inconsistent_output():
    mixed = (fmt.render(fmt.DEMOS[0], "target"), fmt.render(fmt.DEMOS[1], "no-fix"), fmt.render(fmt.DEMOS[2], "target"))
    assert round(fmt.conformance_rate(fmt.run_all(mixed)), 2) == 0.67


def test_examples_that_all_show_one_severity_copy_it():
    out = fmt.run_all(fmt.demo_texts(("h1", "h2", "h3")))
    assert fmt.conformance_rate(out) == 1.0
    assert round(fmt.severity_accuracy(out), 2) == 0.33
    assert {fmt.severity_of(t) for _, t in out} == {"high"}


def test_instructions_alone_leave_three_of_eight_slots_on_target():
    assert fmt.SLOTS_NO_EXAMPLES.count("target") == 3 and len(fmt.SLOTS_NO_EXAMPLES) == 8
    assert not fmt.conforms(fmt.render(fmt.ISSUES[0], "loose-severity"))
    assert all(fmt.detect_style(fmt.render(fmt.ISSUES[0], s)) == s for s in fmt.STYLES)


def test_the_demonstrations_are_not_in_the_test_set():
    assert {d.problem for d in fmt.DEMOS + fmt.DEMOS_HIGH}.isdisjoint({i.problem for i in fmt.ISSUES})
    assert [d.severity for d in fmt.DEMOS] == list(fmt.SEVERITIES)


# ---- Example 2: ambiguity ------------------------------------------------------------------------------------------------
def test_the_reasoning_reader_keeps_three_precedences_from_three_examples():
    assert amb.precedence(amb.EXAMPLES[:3]) == {("order_ref", "account_ref"), ("policy_word", "account_ref"), ("policy_word", "order_ref")}


@pytest.mark.parametrize("reader,examples,expected", [
    ("default", (), (3, 7, 0)),
    ("literal", amb.EXAMPLES[:3], (5, 5, 0)),
    ("general", amb.EXAMPLES[:3], (7, 0, 3)),
    ("general", amb.EXAMPLES, (10, 0, 0)),
])
def test_ambiguous_tool_selection_totals(reader, examples, expected):
    r = amb.evaluate(reader, examples)
    assert (r["correct"], r["wrong"], r["asked"]) == expected


def test_the_literal_reader_only_matches_near_copies():
    near = [r for r, _, _ in amb.REQUESTS if max(amb.jaccard(r, e.request) for e in amb.EXAMPLES[:3]) >= 0.5]
    assert len(near) == 2
    wrong_novel = [r for r, t, _ in amb.REQUESTS if r not in near and amb.decide_literal(r, amb.EXAMPLES[:3]) != t]
    assert len(wrong_novel) == 5


def test_the_gap_is_closed_by_one_example_not_by_more_of_the_same():
    asked = [r for r, _, _ in amb.REQUESTS if amb.decide_general(r, amb.EXAMPLES[:3]) == amb.ASK and r != "I need help with my order."]
    assert len(asked) == 3
    assert all(amb.decide_general(r, amb.EXAMPLES) != amb.ASK for r in asked)
    assert amb.decide_general("I need help with my order.", amb.EXAMPLES) == amb.ASK


def test_every_example_names_a_cue_that_exists_in_its_request():
    for e in amb.EXAMPLES:
        assert {e.chosen, e.beaten} <= amb.features(e.request)


# ---- Example 3: false positives ------------------------------------------------------------------------------------------
@pytest.mark.parametrize("reader,demos,flagged,fp,missed", [
    ("baseline", (), 15, 7, 0),
    ("literal", pat.DEMOS[:4], 14, 6, 0),
    ("general", pat.DEMOS[:4], 8, 1, 1),
    ("general", pat.DEMOS, 9, 1, 0),
])
def test_false_positive_counts(reader, demos, flagged, fp, missed):
    s = pat.score(reader, demos)
    assert (s["flagged"], s["fp"], s["missed"]) == (flagged, fp, missed)


def test_cue_reading_generalises_to_new_acceptable_patterns_and_still_catches_new_issues():
    f = {c.cid: pat.flags(c, "general", pat.DEMOS) for c in pat.CASES}
    assert not any(f[c] for c in ("c02", "c03", "c04", "c05", "c06"))        # new acceptable patterns of the shown families
    assert all(f[c] for c in ("c09", "c10", "c11", "c12", "c15"))            # genuine issues the examples never mention
    assert f["c14"]                                                           # a family with no example is still flagged


def test_a_surface_cue_over_generalises_until_the_boundary_is_shown():
    c13 = next(c for c in pat.CASES if c.cid == "c13")
    assert not pat.flags(c13, "general", pat.DEMOS[:4]) and pat.flags(c13, "general", pat.DEMOS)
    assert "io:write" in pat.features(c13.path, c13.code)


def test_the_literal_reader_only_skips_the_exact_copy():
    assert [c.cid for c in pat.CASES if not pat.flags(c, "literal", pat.DEMOS[:4])] == ["c01"]


# ---- Example 4: extraction -----------------------------------------------------------------------------------------------
def test_the_corpus_has_thirty_present_and_six_absent_fields():
    m = ext.measure()
    assert (m["present"], m["absent"]) == (30, 6)
    assert sum(v is None for d in ext.DOCS for v in d.truth.values()) == 6


@pytest.mark.parametrize("demos,required,correct,null,wrong,fab", [
    ((), False, 22, 14, 0, 0),
    ((), True, 16, 0, 14, 6),
    (ext.DEMOS[:2], True, 16, 0, 14, 6),
    ((ext.DEMOS[0], ext.DEMOS[2]), True, 30, 0, 0, 6),
    ((ext.DEMOS[0], ext.DEMOS[2], ext.DEMOS[3]), True, 36, 0, 0, 0),
])
def test_extraction_scenarios(demos, required, correct, null, wrong, fab):
    m = ext.measure(demos, required)
    assert (m["correct"], m["null"], m["wrong"], m["fabricated"]) == (correct, null, wrong, fab)


def test_a_null_example_is_what_removes_fabrication():
    assert "sample_size" in ext.learn(ext.DEMOS[3:]).null_ok
    assert not ext.learn(ext.DEMOS[:3]).null_ok


def test_a_demonstration_adds_only_the_strategy_it_reproduces():
    learned = ext.learn((ext.DEMOS[2],))
    assert learned.known["sample_size"] == {"methods", "narrative"}
    assert learned.known["duration_minutes"] == {"standard", "informal"}
    assert learned.known["cited_year"] == {"inline", "numeric"}
    assert ext.learn((ext.DEMOS[0],)).known == ext.BASE_KNOWN


def test_every_demonstration_is_reproduced_by_the_fully_taught_extractor():
    learned = ext.learn(ext.DEMOS)
    for d in ext.DEMOS:
        assert ext.extract(d.text, learned, True) == d.answer


# ---- all examples --------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("module", EXAMPLES_MODULES)
def test_examples_run_and_are_deterministic(module):
    a = run_main(module)
    assert a and a == run_main(module)


def test_code_is_standard_library_only_and_makes_no_calls():
    import ccar_f.ts_4_2 as pkg
    from pathlib import Path
    for f in Path(pkg.__file__).parent.glob("*.py"):
        text = f.read_text(encoding="utf-8")
        for banned in ("import subprocess", "import socket", "urllib", "import requests", "http.client", "os.system", "import random", "anthropic", "open("):
            assert banned not in text, f"{f.name} uses {banned}"


# ---- claims made by the exercise solutions -------------------------------------------------------------------------------
def test_exercise_basic_1_one_example_conforms_but_anchors():
    one, two = fmt.run_all(fmt.demo_texts(IDS[:1])), fmt.run_all(fmt.demo_texts(IDS[:2]))
    assert (round(fmt.conformance_rate(one), 2), round(fmt.severity_accuracy(one), 2)) == (0.8, 0.13)
    assert (round(fmt.conformance_rate(two), 2), fmt.severity_accuracy(two)) == (0.85, 1.0)


def test_exercise_int_2_what_the_fourth_example_adds():
    assert ("account_ref", "order_ref") not in amb.precedence(amb.EXAMPLES[:3])
    closure = amb.precedence(amb.EXAMPLES)
    assert ("account_ref", "status_word") in closure and ("policy_word", "status_word") in closure and ("order_ref", "status_word") in closure


def test_exercise_int_3_the_boundary_example_is_the_only_difference_between_c13_and_c01():
    from ccar_f.ts_4_2.patterns import features
    c01, c13 = (next(c for c in pat.CASES if c.cid == x) for x in ("c01", "c13"))
    diff = features(c13.path, c13.code) ^ features(c01.path, c01.code)
    assert diff == {"io:write", "io:cleanup"}


def test_exercise_adv_2_the_fabricated_defaults_are_the_required_field_fill():
    plain = ext.learn(())
    doc = next(d for d in ext.DOCS if d.did == "t11")
    assert ext.extract(doc.text, plain, True) == ext.DEFAULTS
    assert ext.extract(doc.text, plain, False) == {f: None for f in ext.FIELDS}
