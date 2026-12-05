"""TS 1.6 executable examples: task decomposition strategies (deterministic models)."""
from __future__ import annotations

import contextlib
import io
import sys

import pytest

from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_1_6 import ex1_prompt_chain, ex2_attention_dilution, ex3_adaptive_plan, ex4_choose_pattern  # noqa: E402
from ccar_f.ts_1_6.decomposition import (DATA, FILES, adaptive_plan, adaptive_review, impact, integration_pass,  # noqa: E402
                                         interface_listing, local_issues, ordered_plan, prompt_chain,
                                         review_per_file, review_single_pass)

EXAMPLES = [ex1_prompt_chain, ex2_attention_dilution, ex3_adaptive_plan, ex4_choose_pattern]
PATHS = list(FILES)


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


def test_prompt_chain_feeds_each_step_the_previous_output():
    trail = prompt_chain([("a", lambda x: x + 1), ("b", lambda x: x * 10)], 1)
    assert trail == [("a", 2), ("b", 20)]


def test_failing_gate_stops_the_chain_with_a_reason():
    trail = prompt_chain([("a", lambda x: x + 1, lambda out: "too small" if out < 5 else None),
                          ("b", lambda x: x * 10)], 1)
    assert trail == [("a", 2), ("gate failed: a", "too small")]
    stopped = ex1_prompt_chain.chain(PATHS[:-1], PATHS)
    assert stopped[-1] == ("gate failed: 1 per-file analysis", "not analysed: jobs/nightly.py")
    assert len(stopped) == 2                                   # integration and report never ran


def test_per_file_plus_integration_finds_what_a_single_pass_misses():
    total = sum(len(local_issues(p)) for p in PATHS)
    assert len(review_single_pass(PATHS)) == 5 < total == len(review_per_file(PATHS)) == 8
    assert {i["file"] for i in integration_pass(interface_listing(PATHS))} == {"billing/invoice.py", "api/routes.py"}


def test_integration_pass_sees_only_interfaces():
    listing = interface_listing(PATHS)
    assert all(set(v) == {"exports", "imports"} for v in listing.values())   # no code, lines or issues
    cross = integration_pass(listing)
    assert all("line" not in i for i in cross)                               # never reports local issues
    local_kinds = {i["kind"] for p in PATHS for i in local_issues(p)}
    assert not local_kinds & {i["kind"] for i in cross}                       # and the local pass never reports interfaces


def test_plan_ranks_by_impact_and_respects_dependencies():
    mods = DATA["legacy"]["modules"]
    assert max(mods, key=lambda m: impact(mods[m])) == "payments"
    plan = ordered_plan(mods)
    assert plan.index("ledger") < plan.index("payments")      # dependency first


def test_adaptive_plan_replans_on_discovery():
    log = adaptive_plan(DATA["legacy"])
    steps = [e["step"] for e in log]
    assert steps[:2] == ["map", "plan"] and "replan" in steps
    tested = [e["module"] for e in log if e["step"] == "test"]
    assert tested == ["ledger", "clock", "payments", "auth"]
    assert "clock" not in log[1]["order"]                     # not in the initial plan
    replan = next(e for e in log if e["step"] == "replan")
    assert replan["reason"] == "payments depends on untested clock" and replan["order"][0] == "clock"


def test_adaptive_plan_handles_a_budget_larger_than_the_codebase():
    assert len([e for e in adaptive_plan(DATA["legacy"], budget=50) if e["step"] == "test"]) == 6


def test_fixed_plan_misses_the_discovered_dependency():
    assert "clock" not in ordered_plan(DATA["legacy"]["modules"])


def test_pattern_choice_rule():
    expected = {
        "security + style + tests review of a PR": "prompt chaining (fixed sequential pipeline)",
        "add comprehensive tests to a legacy codebase": "dynamic adaptive decomposition",
        "nightly migration report with fixed sections": "prompt chaining (fixed sequential pipeline)",
        "investigate intermittent checkout failures": "dynamic adaptive decomposition",
    }
    assert {n: ex4_choose_pattern.choose(t) for n, t in ex4_choose_pattern.TASKS.items()} == expected
    unclear = {"aspects_known_up_front": False, "next_step_depends_on_findings": False}
    assert ex4_choose_pattern.choose(unclear) == "map the task first, then decide"


def test_adaptive_planning_on_a_predictable_review_only_adds_a_planning_step():
    log = adaptive_review(PATHS)
    assert [e["task"] for e in log if e["step"] == "run"] == [f"analyse {p}" for p in PATHS] + ["integration pass"]
    assert sum(e["step"] == "plan" for e in log) == 1


@pytest.mark.parametrize("module", EXAMPLES, ids=lambda m: m.__name__.rsplit(".", 1)[-1])
def test_examples_are_deterministic(module):
    assert run_main(module) == run_main(module)
