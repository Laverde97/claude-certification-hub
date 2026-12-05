"""TS 1.7 executable examples: named sessions, staleness, change notices, fresh starts (teaching model)."""
from __future__ import annotations

import contextlib
import io
import json
import sys

import pytest

from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_1_7 import ex1_named_resume, ex2_inform_changes, ex3_fresh_with_summary, ex4_choose_strategy  # noqa: E402
from ccar_f.ts_1_7.sessions import (WORKSPACES, NamedSessionStore, change_notice, choose_strategy,  # noqa: E402
                                    stale_files, structured_summary)

EXAMPLES = [ex1_named_resume, ex2_inform_changes, ex3_fresh_with_summary, ex4_choose_strategy]


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


def fresh_day1():
    store = NamedSessionStore()
    return store, ex1_named_resume.day1(store)


def test_resume_by_name_returns_the_same_history():
    store, sid = fresh_day1()
    assert store.resume_named(ex1_named_resume.NAME) == sid
    with pytest.raises(KeyError):
        store.resume_named("auth-tll-investigation")
    with pytest.raises(ValueError):
        store.create_named(ex1_named_resume.NAME, "again")


def test_fork_is_an_independent_copy():
    store, sid = fresh_day1()
    branch = store.resume_named(ex1_named_resume.NAME, fork_session=True)
    store.note(branch, "branch-only note")
    assert branch != sid and "branch-only note" not in store.findings(sid)


def test_staleness_is_detected_from_recorded_hashes():
    store, sid = fresh_day1()
    assert stale_files(store, sid, WORKSPACES["day1"]) == {}
    assert stale_files(store, sid, WORKSPACES["day2_small_change"]) == {"auth/session.py": "changed"}
    assert stale_files(store, sid, WORKSPACES["day2_refactor"]) == {
        "auth/session.py": "deleted", "auth/login.py": "deleted", "api/middleware.py": "changed"}


def test_informed_resume_rereads_only_changed_files_and_clears_staleness():
    store, sid = fresh_day1()
    today = WORKSPACES["day2_small_change"]
    stale = stale_files(store, sid, today)
    assert ex2_inform_changes.answer_from_history(store, sid) == "TOKEN_TTL = 3600"     # stale answer
    notice = change_notice(stale, [])
    assert "auth/session.py (changed)" in notice and "Do not rely on your earlier results" in notice
    assert "Changed files you have not read: api/routes.py" in change_notice(stale, ["api/routes.py"])
    for p in stale:
        store.read_file(sid, today, p)
    assert stale_files(store, sid, today) == {} and ex2_inform_changes.answer_from_history(store, sid) == "TOKEN_TTL = 900"


def test_fresh_session_carries_conclusions_not_stale_results():
    store, sid = fresh_day1()
    stale = stale_files(store, sid, WORKSPACES["day2_refactor"])
    summary = json.loads(structured_summary(store, sid, stale))
    assert summary["findings_from_previous_session"] and summary["files_changed_since"] == sorted(stale)
    assert "hypotheses" in summary["instruction"]
    assert all(f.startswith("Hypothesis: ") for f in summary["findings_from_previous_session"])   # never stated as fact
    fresh = store.create_named("v2", json.dumps(summary))
    assert [m["role"] for m in store.sessions[fresh]] == ["user"]


def test_strategy_rule():
    assert choose_strategy({}, 3) == "resume as is"
    assert choose_strategy({"a": "changed"}, 3) == "resume and inform about changed files"
    assert choose_strategy({"a": "x", "b": "x"}, 3) == "start fresh with a structured summary"
    assert choose_strategy({}, 3, prior_context_relevant=False) == "start fresh"


@pytest.mark.parametrize("module", EXAMPLES, ids=lambda m: m.__name__.rsplit(".", 1)[-1])
def test_examples_are_deterministic(module):
    assert run_main(module) == run_main(module)
