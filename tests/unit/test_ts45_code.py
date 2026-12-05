"""TS 4.5 executable examples: route choice, deadline arithmetic, mock batch, resubmission and sampling."""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import pytest
from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_4_5 import ex1_choose, ex2_cadence, ex3_results, ex4_sample  # noqa: E402
from ccar_f.ts_4_5.model import CONTRACTS, check_requests, make_request, process  # noqa: E402
from ccar_f.ts_4_5.recovery import action, follow_up, split  # noqa: E402
from ccar_f.ts_4_5.sample import campaign, failures, first_n, per_kind  # noqa: E402
from ccar_f.ts_4_5.schedule import choose, longest_window, worst_case  # noqa: E402

MODULES = [ex1_choose, ex2_cadence, ex3_results, ex4_sample]


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


def batch():
    requests = [make_request(c, t) for c, (t, _) in CONTRACTS.items()]
    return requests, process(requests, {c: f for c, (_, f) in CONTRACTS.items()})


def test_deadline_arithmetic_in_pages_and_exercises():
    assert longest_window(40, 2) == 14 and longest_window(40, 2, 6) == 8
    assert longest_window(26, 2) is None
    assert longest_window(54, 3, 8) == 19 and worst_case(12, 3, 8) == 47   # intermediate 1
    assert longest_window(35, 1, 2) == 8                                   # advanced 1
    assert longest_window(39, 2, 6) == 7                                   # practice question


def test_route_rule():
    assert choose(True, False, 100, 0, 0)[0] == "synchronous"
    assert choose(False, True, 100, 0, 0)[0] == "synchronous"
    assert choose(False, False, 12, 1, 2)[0] == "synchronous"
    assert choose(False, False, 240, 4, 30)[0] == "batch"


def test_custom_id_checks():
    assert check_requests([make_request("rcpt-b04-0017-p2", 1)]) == []
    assert check_requests([make_request("2026/branch 4/receipt.0017.pdf", 1)])
    assert check_requests([make_request("a", 1), make_request("a", 1)])
    assert check_requests([make_request("x" * 65, 1)])


def test_results_are_complete_but_reordered():
    requests, results = batch()
    sent = [r["custom_id"] for r in requests]
    got = [r["custom_id"] for r in results]
    assert sorted(got) == sorted(sent) and all(a != b for a, b in zip(sent, got))


def test_follow_up_resends_only_what_needs_work():
    requests, results = batch()
    again, plan = follow_up(requests, results)
    assert plan == {"lease-001": "keep", "lease-002": "split document", "lease-003": "raise max_tokens",
                    "lease-004": "send unchanged", "lease-005": "send unchanged", "lease-006": "keep"}
    assert [r["custom_id"] for r in again] == ["lease-002_part1", "lease-002_part2", "lease-002_part3",
                                              "lease-003", "lease-004", "lease-005"]
    assert not check_requests(again)
    assert {r["result"]["type"] for r in process(again, {})} == {"succeeded"}
    assert sum(size for _, size in split("d", 240_000)) == 240_000


def test_identifier_length_and_round_cap():
    assert all(len(part) <= 64 for part, _ in split("x" * 58, 240_000))
    with pytest.raises(ValueError):
        split("x" * 59, 240_000)
    requests, results = batch()
    again, plan = follow_up(requests, results, round_number=3)
    assert again == [] and plan["lease-004"] == "route to a person" and plan["lease-001"] == "keep"


def test_other_outcomes():
    assert action({"type": "canceled"}) == "ask why it was canceled"
    assert action({"type": "succeeded", "message": {"stop_reason": "tool_use"}}) == "inspect"


def test_sample_claims():
    assert failures(first_n(30), 1) == [] and len(failures(per_kind(10), 1)) == 20
    assert campaign(1)["cost"] == 2600 and campaign(2, 30, 2)["cost"] == 2260
    n = 10_000                                                             # intermediate 3
    assert (n + 1_200) * 0.5 == 5_600 and 200 + (n + 300) * 0.5 == 5_350


@pytest.mark.parametrize("module", MODULES)
def test_examples_run_and_are_deterministic(module):
    a = run_main(module)
    assert a and a == run_main(module)


def test_code_is_standard_library_only_and_makes_no_calls():
    import ccar_f.ts_4_5 as pkg
    for f in Path(pkg.__file__).parent.glob("*.py"):
        text = f.read_text(encoding="utf-8")
        for banned in ("import subprocess", "import socket", "urllib", "import requests", "http.client", "os.system", "import random", "anthropic", "open("):
            assert banned not in text, f"{f.name} uses {banned}"
