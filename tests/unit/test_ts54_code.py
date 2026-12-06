"""TS 5.4 executable examples: the window model, delegation, notes, briefs, compaction and resuming from a manifest."""
from __future__ import annotations

import contextlib
import io
import json
import sys
from pathlib import Path

import pytest
from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_5_4 import ex1_degradation, ex2_delegation, ex3_notes, ex4_phases, ex5_resume, ex6_transfer  # noqa: E402
from ccar_f.ts_5_4.engine import (Context, ContextOverflow, Crash, Workspace, answer, cite_from_notes, compact, consume_brief,  # noqa: E402
                                  coordinator_run, explore, facts_in, notes_entry, phase_one, run_subagent, run_subagent_batch,
                                  symbol_exists, trace_area)
from ccar_f.ts_5_4.world import ferry_world, rank_files, warehouse_world  # noqa: E402

MODULES = [ex1_degradation, ex2_delegation, ex3_notes, ex4_phases, ex5_resume, ex6_transfer]


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


def test_window_drops_oldest_first_and_rejects_what_cannot_fit():
    ctx = Context("t", 9)
    ctx.add("task", "task", "a b", pinned=True)
    ctx.add("x", "first", "one two three four")
    ctx.add("x", "second", "five six seven eight")
    assert ctx.dropped == ["first"] and ctx.words == 6
    with pytest.raises(ContextOverflow):
        ctx.add("x", "huge", "w " * 20)


def test_direct_exploration_loses_early_findings_and_a_bigger_window_only_delays():
    world = ferry_world()
    run = explore(world, limit=700)
    assert run.specific == 3 and run.read_words == 1694 and run.dropped == 10
    assert [kind for _, kind, _ in run.answers] == ["generic"] * 5 + ["specific"] * 3
    assert run.answers[0][2] == "usual layout for seat holds: a service class"
    assert explore(world, limit=1500).specific == 7 and explore(world, limit=2500).specific == 8
    assert explore(world, limit=1650).specific < 8 <= explore(world, limit=1700).specific   # just above the words read
    out = run_main(ex1_degradation)
    assert "specific answers: 3 of 8; words read: 1694" in out and "smallest window (in steps of 50) that keeps all eight findings: 1700" in out


def test_delegation_moves_the_reading_without_removing_it():
    world = ferry_world()
    direct, bounded = explore(world), explore(world, delegate=True)
    assert (bounded.specific, bounded.main_demand, bounded.subagent_words) == (8, 86, 1813)
    assert direct.main_demand == 863 and direct.read_words + direct.subagent_words == 1694
    assert bounded.read_words + bounded.subagent_words == 1899
    out = run_main(ex2_delegation)
    assert "total read 1694" in out and "total read 1899" in out


def test_delegation_anti_patterns():
    world = ferry_world()
    dump = explore(world, delegate=True, unbounded=True)
    assert dump.specific == 3 and dump.main_demand == 905
    q = world.questions[1]
    assert len(run_subagent(world, q, unbounded=True).text.split()) == 241 and len(run_subagent(world, q).text.split()) == 13
    blind = run_subagent(world, q, tell_what_to_find=False)
    assert blind.key is None and blind.text.startswith("NO FINDING")
    assert run_subagent(world, q).key == q.key


def test_questions_resolve_to_the_declared_findings():
    for world in (ferry_world(), warehouse_world()):
        for q in world.questions:
            top = rank_files(world, q.terms)[0]
            assert q.key.startswith(top + "::"), q.qid
    assert answer(Context("t", 50), ferry_world().questions[0])[0] == "generic"


def test_notes_keep_findings_and_fail_when_unread_or_dumped():
    world = ferry_world()
    good = explore(world, notes="concise", read_notes=True)
    assert good.specific == 8 and good.notes_words == 87
    assert explore(world, notes="concise", read_notes=False).specific == 3
    dump = explore(world, notes="dump", read_notes=True)
    assert dump.specific == 3 and dump.notes_words == 1563 and "do not fit a window of 700" in dump.note
    out = run_main(ex3_notes)
    assert "one line per finding, read back" in out and "notes 1563 words" in out


def test_facts_come_from_parsing_the_text():
    assert facts_in("Q1: bookings/holds.py::SeatHoldReaper -- x\nQ2: fares/calculator.py::FareCalculator") == (
        "bookings/holds.py::SeatHoldReaper", "fares/calculator.py::FareCalculator")
    assert facts_in("bookings/holds.py:12:class SeatHoldReaper") == ()


def test_compaction_keeps_only_what_the_focus_names():
    world = ferry_world()
    assert explore(world, compact_after="Q3").specific == 3
    assert explore(world, compact_after="Q3", focus=("holds", "calculator")).specific == 5
    assert explore(world, notes="concise", read_notes=True, compact_after="Q3").specific == 8
    ctx = Context("t", 500)
    ctx.add("task", "task", "task", pinned=True)
    ctx.add("read", "r", "# a/b.py::Thing\nbody")
    compact(ctx, ("Thing",))
    assert ctx.facts == ("a/b.py::Thing",) and ctx.items[-1].pinned


def test_phase_briefs():
    world = ferry_world()
    summary, transcript, survey_words = phase_one(world)
    assert survey_words == 1876 and len(facts_in(summary)) == 5
    results = {}
    for name, brief in {"none": "", "vague": "Earlier we looked at fares and bookings; they seem important.", "summary": summary, "raw": transcript}.items():
        traces = [trace_area(world, a, brief) for a in world.areas]
        results[name] = (sum(t.words_read for t in traces), sum(t.reads for t in traces), {t.area: t.callers for t in traces})
    assert [results[k][0] for k in ("none", "vague", "summary", "raw")] == [2911, 2961, 1114, 10379]
    assert [results[k][1] for k in ("none", "vague", "summary", "raw")] == [9, 9, 0, 0]
    assert len({json.dumps(v[2], sort_keys=True) for v in results.values()}) == 1
    assert results["summary"][2]["fares"] == ["fares/surcharges.py", "payments/ledger.py"] and results["summary"][2]["notify"] == []
    assert "same findings: True" in run_main(ex4_phases)


def test_resume_from_a_manifest():
    world = ferry_world()
    full = coordinator_run(world, Workspace(), resume=False)
    assert full["words"] == 2911 and full["status"] == "complete"
    ws = Workspace()
    with pytest.raises(Crash):
        coordinator_run(world, ws, resume=False, crash_after="ops")
    assert sorted(ws.files) == ["manifest.json", "state/bookings.json", "state/fares.json"]
    out = coordinator_run(world, ws, resume=True)
    assert out["reused"] == ["bookings", "fares"] and out["reran"] == ["ops", "notify", "payments"] and out["words"] == 1436
    assert out["results"] == full["results"]


def test_stale_state_and_torn_manifest():
    world = ferry_world()
    renamed = ferry_world()
    renamed.files["bookings/holds.py"] = renamed.files["bookings/holds.py"].replace("SeatHoldReaper", "HoldExpiryJob")
    ws = Workspace()
    with pytest.raises(Crash):
        coordinator_run(world, ws, resume=False, crash_after="ops")
    blind = coordinator_run(renamed, ws, resume=True)
    assert blind["results"]["bookings"].endswith("SeatHoldReaper")
    ws = Workspace()
    with pytest.raises(Crash):
        coordinator_run(world, ws, resume=False, crash_after="ops")
    checked = coordinator_run(renamed, ws, resume=True, validate=True)
    assert checked["results"]["bookings"].endswith("HoldExpiryJob") and "bookings" in checked["reran"] and checked["reused"] == ["fares"]
    # in-place manifest write interrupted: unreadable, cannot resume
    ws = Workspace()
    with pytest.raises(Crash):
        coordinator_run(world, ws, resume=False, atomic=False, tear_manifest_after="fares")
    assert len(ws.files["manifest.json"]) == 25
    assert coordinator_run(world, ws, resume=True, atomic=False)["status"] == "cannot resume"
    # atomic write: the previous manifest stays valid and only a temporary file is left over
    ws = Workspace()
    with pytest.raises(Crash):
        coordinator_run(world, ws, resume=False, tear_manifest_after="fares")
    assert sorted(json.loads(ws.files["manifest.json"])["agents"]) == ["bookings"] and "manifest.json.tmp" in ws.files
    safe = coordinator_run(world, ws, resume=True)
    assert safe["reused"] == ["bookings"] and safe["reran"] == ["fares", "ops", "notify", "payments"]


def test_group_size_decides_how_many_answers_survive_in_a_subagent():
    """Ex2 Part D: a subagent window fills like the parent's, so the groups of 8, 4, 2 and 1 give 3, 6, 8 and 8 specific answers."""
    world = ferry_world()
    qs = list(world.questions)
    results = {}
    for size in (8, 4, 2, 1):
        specific = sum(run_subagent_batch(world, qs[i:i + size])[0] for i in range(0, len(qs), size))
        results[size] = specific
    assert results == {8: 3, 4: 6, 2: 8, 1: 8}
    assert run_subagent_batch(world, qs[:1])[1] > 0
    out = run_main(ex2_delegation)
    assert "1 subagent(s) with 8 question(s) each: specific 3 of 8" in out and "8 subagent(s) with 1 question(s) each: specific 8 of 8" in out


def test_a_stale_notes_entry_is_caught_by_the_revision_check():
    """Ex3 Part D: the entry records revision and hash; after a rename the unchecked citation names a symbol that is gone."""
    world = ferry_world()
    entry = notes_entry(world, "bookings/holds.py::SeatHoldReaper")
    assert entry["revision"] == world.version and len(entry["hash"]) == 8 and symbol_exists(world, entry["key"])
    assert cite_from_notes(world, entry, check_revision=True) == ("as written", "bookings/holds.py::SeatHoldReaper")
    renamed = ferry_world()
    renamed.files["bookings/holds.py"] = renamed.files["bookings/holds.py"].replace("SeatHoldReaper", "HoldExpiryJob")
    assert cite_from_notes(renamed, entry, check_revision=False) == ("as written", "bookings/holds.py::SeatHoldReaper")
    assert not symbol_exists(renamed, entry["key"])
    assert cite_from_notes(renamed, entry, check_revision=True) == ("recheck", "bookings/holds.py::HoldExpiryJob")
    assert symbol_exists(renamed, "bookings/holds.py::HoldExpiryJob")
    out = run_main(ex3_notes)
    assert "revision check off" in out and "the symbol exists in the code now: False" in out and "HoldExpiryJob" in out


def test_a_labelled_guess_is_checked_and_an_unlabelled_one_is_repeated_as_fact():
    """Ex4 Part B: the brief carries a false guess (the SMS gateway expires seat holds)."""
    world = ferry_world()
    verified = "verified: bookings/holds.py::SeatHoldReaper -- expires"
    false_guess = "notify/sms.py::SmsGateway -- expires"
    labelled = consume_brief(world, verified + "\nsuspected: " + false_guess)
    unlabelled = consume_brief(world, verified + "\n" + false_guess)
    assert [kind for kind, _ in labelled] == ["repeated as fact", "rejected"]
    assert [kind for kind, _ in unlabelled] == ["repeated as fact", "repeated as fact"]
    out = run_main(ex4_phases)
    assert "false statements the final report will make: 0" in out and "false statements the final report will make: 1" in out


def test_manifest_written_before_its_state_loses_the_agent_on_resume():
    """Ex5 Part E: the manifest says 'complete' for an agent whose state file was torn."""
    world = ferry_world()
    ws = Workspace()
    with pytest.raises(Crash):
        coordinator_run(world, ws, resume=False, manifest_first=True, tear_state_of="fares")
    assert sorted(json.loads(ws.files["manifest.json"])["agents"]) == ["bookings", "fares"]
    assert ws.files.get("state/fares.json", "") == ""
    bad = coordinator_run(world, ws, resume=True, trust_manifest=True)
    assert bad["lost"] == ["fares"] and "fares" not in bad["reran"]
    ws = Workspace()
    with pytest.raises(Crash):
        coordinator_run(world, ws, resume=False, tear_state_of="fares")
    assert sorted(json.loads(ws.files["manifest.json"])["agents"]) == ["bookings"]
    good = coordinator_run(world, ws, resume=True, trust_manifest=True)
    assert good["lost"] == [] and good["reran"] == ["fares", "ops", "notify", "payments"]
    out = run_main(ex5_resume)
    assert "resume that believes the manifest: lost ['fares']" in out and "resume that believes the manifest: lost []" in out


def test_transfer_runs_on_the_same_engine():
    world = warehouse_world()
    direct = explore(world, limit=450)
    assert direct.specific == 2 and explore(world, limit=450, delegate=True).specific == 6
    assert explore(world, limit=450, notes="concise", read_notes=True).specific == 6
    assert "specific 6 of 6" in run_main(ex6_transfer)


@pytest.mark.parametrize("module", MODULES)
def test_examples_run_and_are_deterministic(module):
    a = run_main(module)
    assert a and a == run_main(module)


def test_code_is_standard_library_only_and_makes_no_calls():
    import ccar_f.ts_5_4 as pkg
    for f in Path(pkg.__file__).parent.glob("*.py"):
        text = f.read_text(encoding="utf-8")
        for banned in ("import subprocess", "import socket", "urllib", "import requests", "http.client", "os.system", "import random", "anthropic", "open(", "import time", "sleep("):
            assert banned not in text, f"{f.name} uses {banned}"
