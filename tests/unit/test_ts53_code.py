"""TS 5.3 executable examples: failure reports, local recovery, suppression, abort and coverage notes."""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import pytest
from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_5_3 import ex1_generic, ex2_empty, ex3_local, ex4_abort, ex5_coverage, ex6_transfer  # noqa: E402
from ccar_f.ts_5_3.coordinator import caveat_missing, coverage_summary, decide, render, run_aborting, run_degrading  # noqa: E402
from ccar_f.ts_5_3.report import (MAX_LOCAL_ATTEMPTS, final_message, generic, investigate, process_batch, read_final_message,  # noqa: E402
                                  repeat_refused, retry_without_cap, structured, suppressed, tool_result_block)
from ccar_f.ts_5_3.world import TOPICS, Feed, make_world  # noqa: E402

MODULES = [ex1_generic, ex2_empty, ex3_local, ex4_abort, ex5_coverage, ex6_transfer]


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


def test_generic_status_costs_repeat_calls_and_loses_the_alternative():
    out = run_main(ex1_generic)
    assert "3 of 6 topics fully answered, 0 with caveats, 3 not answered; repeat calls to feeds that cannot recover: 3" in out
    assert "3 of 6 topics fully answered, 2 with caveats, 1 not answered; repeat calls to feeds that cannot recover: 0" in out
    feeds = make_world()
    lines, actions = run_degrading(feeds, TOPICS, "q", "generic")
    assert [a.kind for _, a in actions].count("blind") == 3
    assert {ln["topic"]: ln["status"] for ln in lines}["Tariffs"] == "gap"       # the archive is never found
    lines, actions = run_degrading(make_world(), TOPICS, "q", "structured")
    statuses = {ln["topic"]: ln["status"] for ln in lines}
    assert statuses["Tariffs"] == "alternative" and statuses["Vessel arrivals"] == "partial" and statuses["Weather windows"] == "gap"
    assert "credential has no read scope" in next(ln for ln in lines if ln["topic"] == "Weather windows")["note"]


def test_message_boundary_helpers():
    r = investigate(make_world()["tariffs"], "q")
    assert read_final_message(final_message(r)) == structured(r)
    block = tool_result_block(r)
    assert block["is_error"] is True and "denied" in block["content"] and set(block) == {"type", "is_error", "content"}
    ok = tool_result_block(investigate(make_world()["berths"], "q"))
    assert ok["is_error"] is False


def test_suppression_makes_failure_and_empty_identical_and_structure_separates_them():
    msgs = {}
    for denied in (False, True):
        feeds = make_world(customs_denied=denied)
        msgs[denied] = (suppressed(investigate(feeds["customs"], "q")), structured(investigate(make_world(customs_denied=denied)["customs"], "q")))
    assert msgs[False][0] == msgs[True][0] == {"status": "ok", "items": []}
    assert decide(msgs[False][0]).kind == decide(msgs[True][0]).kind == "record_none"
    assert decide(msgs[False][1]).kind == "record_none" and decide(msgs[True][1]).kind == "gap"
    assert generic(investigate(make_world(customs_denied=True)["customs"], "q")) == {"status": "error", "message": "lookup failed"}
    out = run_main(ex2_empty)
    assert "3 calls, no new information" in out and "identical messages" in out


def test_local_recovery_cap_and_refusal():
    feeds = make_world()
    r = investigate(feeds["rail"], "q")
    assert r.outcome == "ok" and r.attempts == 2
    assert structured(investigate(make_world()["rail"], "q", local_recovery=False))["status"] == "error"
    assert decide(structured(investigate(make_world()["rail"], "q", local_recovery=False))).kind == "retry_later"
    down = make_world(rail_down=True)
    r = investigate(down["rail"], "q")
    assert MAX_LOCAL_ATTEMPTS == 3 and down["rail"].calls == 3 and r.outcome == "failed" and r.attempts == 3 and r.retryable
    feeds = make_world()
    r = investigate(feeds["tariffs"], "q")
    assert feeds["tariffs"].calls == 1 and r.failure_type == "denied" and not r.retryable and r.alternatives == ["tariffs_archive"]
    out = run_main(ex3_local)
    for line in ("calls made by the subagent: 3 (cap 3)", "attempts        : 3", "retryable       : True", "calls made: 1; failure_type denied; retryable False",
                 "calls made: 3; answers: ['denied', 'denied', 'denied']; failure_type denied", "calls made: 50; stopped by: safety stop",
                 "{'status': 'complete', 'processed': 3}", "'skipped': ['r2', 'r4'], 'total': 5"):
        assert line in out


def test_described_anti_patterns_are_run():
    assert repeat_refused(make_world()["tariffs"], "q") == {"calls": 3, "failure_type": "denied", "answers": ["denied"] * 3}
    assert retry_without_cap(Feed("x", [("timeout",)]), "q")["stopped_by"] == "safety stop"
    assert retry_without_cap(Feed("x", [("timeout",), ("ok", ["a"])]), "q") == {"calls": 2, "result": ["a"], "stopped_by": "success"}
    recs = [{"id": "a"}, {"id": "b", "bad": True}]
    assert process_batch(recs, False)["status"] == "complete" and process_batch(recs, True)["skipped"] == ["b"]


def test_coordinator_retry_accepts_an_empty_answer():
    feeds = {"f": Feed("f", [("timeout",), ("empty",)])}
    lines, _ = run_degrading(feeds, [("T", "f")], "q", local_recovery=False)
    assert lines[0]["status"] == "none_found" and "matched nothing" in lines[0]["note"]


def test_abort_loses_what_continuing_keeps():
    aborted = run_aborting(make_world(), TOPICS, "q")
    assert [ln["status"] for ln in aborted] == ["supported", "none_found", "gap", "not_run", "not_run", "not_run"]
    assert coverage_summary(aborted) == "2 of 6 topics fully answered, 0 with caveats, 4 not answered"
    kept, _ = run_degrading(make_world(), TOPICS, "q")
    assert coverage_summary(kept) == "3 of 6 topics fully answered, 2 with caveats, 1 not answered"
    out = run_main(ex4_abort)
    assert "2 of 6 topics fully answered" in out and "3 of 6 topics fully answered" in out


def test_coverage_annotations():
    lines, _ = run_degrading(make_world(), TOPICS, "q")
    assert caveat_missing(lines, False) == ["Vessel arrivals", "Tariffs", "Weather windows"]
    assert caveat_missing(lines, True) == []
    plain = render(lines, annotated=False)
    assert "Weather" not in plain and "Weather windows" in render(lines)
    assert "PARTIAL" in render(lines) and "ALTERNATIVE" in render(lines) and "GAP" in render(lines)
    out = run_main(ex5_coverage)
    assert "topics that need a caveat and show none: 3 (Vessel arrivals, Tariffs, Weather windows)" in out
    assert "topics that need a caveat and show none: 0" in out


def test_decide_table():
    assert decide({"status": "ok", "items": ["x"]}).kind == "use"
    assert decide({"status": "ok", "items": []}).kind == "record_none"
    assert decide({"status": "partial", "failure_type": "cutoff", "partial_results": [1], "total": 2}).kind == "use_partial"
    assert decide({"status": "error", "failure_type": "timeout", "attempts": 3, "retryable": True, "alternatives": []}).kind == "retry_later"
    assert decide({"status": "error", "failure_type": "denied", "alternatives": ["b"]}).kind == "alternative"
    assert decide({"status": "error", "failure_type": "denied", "alternatives": []}).kind == "gap"
    assert decide({"status": "error", "message": "lookup failed"}).kind == "blind"


def test_transfer_example_runs_on_the_same_engine():
    out = run_main(ex6_transfer)
    assert "3 of 5 topics fully answered, 2 with caveats, 0 not answered" in out
    for line in ("Yen               -> alternative", "Franc             -> record_none", "Australian dollar -> use_partial"):
        assert line in out


def test_exercise_claims():
    # Basic 1: five portals
    portals = {
        "A": Feed("A", [("ok", ["p"] * 14)]), "B": Feed("B", [("empty",)]), "C": Feed("C", [("timeout",), ("ok", ["p"])]),
        "D": Feed("D", [("denied",)]), "E": Feed("E", [("cutoff", ["p"] * 40, 60)]),
    }
    r = {k: investigate(f, "addr") for k, f in portals.items()}
    assert (r["A"].outcome, len(r["A"].items)) == ("ok", 14)
    assert r["B"].outcome == "empty" and decide(structured(r["B"])).kind == "record_none"
    assert r["C"].outcome == "ok" and r["C"].attempts == 2 and decide(structured(r["C"])).kind == "use"
    assert r["D"].outcome == "failed" and not r["D"].retryable and portals["D"].calls == 1
    assert r["E"].outcome == "partial" and len(r["E"].items) == 40 and r["E"].total == 60
    # Intermediate 1: five sources give two fully answered, two with caveats, one gap
    sources = [("Grants", "grants", Feed("grants", [("ok", ["r"] * 31)])), ("Survey", "survey", Feed("survey", [("empty",)])),
               ("Repository", "repo", Feed("repo", [("denied",)], ("summary",))), ("News", "news", Feed("news", [("timeout",)])),
               ("Newsletter", "nl", Feed("nl", [("cutoff", ["i"] * 9, 14)]))]
    feeds = {k: f for _, k, f in sources}
    feeds["summary"] = Feed("summary", [("ok", ["public summary"])])
    lines, _ = run_degrading(feeds, [(t, k) for t, k, _ in sources], "q")
    assert [ln["status"] for ln in lines] == ["supported", "none_found", "alternative", "gap", "partial"]
    assert coverage_summary(lines) == "2 of 5 topics fully answered, 2 with caveats, 1 not answered"
    assert feeds["news"].calls == 4   # three local attempts, then the coordinator's one retry
    # Intermediate 3: the pipeline outcomes map to the same statuses
    pk = {"auth": Feed("auth", [("denied",)]), "icons": Feed("icons", [("empty",)]), "billing": Feed("billing", [("cutoff", ["t"] * 7, 10)]), "search": Feed("search", [("ok", ["t"])])}
    lines, _ = run_degrading(pk, [(k, k) for k in pk], "q")
    assert {ln["topic"]: ln["status"] for ln in lines} == {"auth": "gap", "icons": "none_found", "billing": "partial", "search": "supported"}


@pytest.mark.parametrize("module", MODULES)
def test_examples_run_and_are_deterministic(module):
    a = run_main(module)
    assert a and a == run_main(module)


def test_code_is_standard_library_only_and_makes_no_calls():
    import ccar_f.ts_5_3 as pkg
    for f in Path(pkg.__file__).parent.glob("*.py"):
        text = f.read_text(encoding="utf-8")
        for banned in ("import subprocess", "import socket", "urllib", "import requests", "http.client", "os.system", "import random", "anthropic", "open(", "import time", "sleep("):
            assert banned not in text, f"{f.name} uses {banned}"
