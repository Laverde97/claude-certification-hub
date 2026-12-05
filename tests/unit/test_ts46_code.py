"""TS 4.6 executable examples: request contents, conflicts, data flow and routing."""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import pytest
from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_4_6 import ex1_context, ex2_passes, ex3_routing  # noqa: E402
from ccar_f.ts_4_6.model import handoff_with_rationale, independent_review, inspect, self_review  # noqa: E402
from ccar_f.ts_4_6.passes import FILES, LOCAL, conflicts, data_flow, mismatches, plan  # noqa: E402
from ccar_f.ts_4_6.routing import FINDINGS, measured, naive, route  # noqa: E402

MODULES = [ex1_context, ex2_passes, ex3_routing]
BY_ID = {f["id"]: f for f in FINDINGS}


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


def test_only_the_independent_request_leaves_out_the_rationale():
    assert inspect(self_review())["author_reasoning"]
    rationale = inspect(handoff_with_rationale())
    assert rationale["messages"] == 1 and rationale["author_reasoning"]
    clean = inspect(independent_review())
    assert not clean["author_reasoning"] and clean["requirement"] and clean["code"]


def test_the_page_claim_about_the_charge_function():
    from ccar_f.ts_4_6.model import CODE
    scope: dict = {}
    exec(CODE, scope)  # the invented two-line function under review
    assert scope["charge"](30, 3) == 0


def test_passes_conflicts_and_data_flow():
    steps = plan(list(FILES))
    assert [k for k, _ in steps] == ["local"] * 4 + ["integration"]
    assert conflicts(LOCAL) == {"plate-written-to-log": {"flag": ["entry.py"], "accept": ["receipt.py"]}}
    assert len(data_flow(FILES)) == 3
    assert [(k, r.split(":")[0]) for k, _, r in mismatches(FILES)] == [("started_at", "tariff.py"), ("amount", "refund.py")]
    orphan = {"a.py": {"writes": {}, "reads": {"nobody_writes": "x"}}}
    assert data_flow(orphan) == []                                          # self-check 2


def test_routing_claims():
    assert naive(BY_ID["F3"]) == "drop" and route(BY_ID["F3"]) == "person, first"
    assert naive(BY_ID["F4"]) == "post" and route(BY_ID["F4"]) == "log for audit"
    assert measured("naming", "high")[0] == 0.55 and route(BY_ID["F5"]) == "person, queue"
    assert route(BY_ID["F1"]) == "post"
    new = {**BY_ID["F1"], "category": "performance", "severity": "low"}
    assert measured("performance", "high") == (None, 0) and route(new) == "person, queue"


def test_advanced_exercise_arithmetic():
    assert (114 / 120, 30 / 50, 9 / 10) == (0.95, 0.6, 0.9)


@pytest.mark.parametrize("module", MODULES)
def test_examples_run_and_are_deterministic(module):
    a = run_main(module)
    assert a and a == run_main(module)


def test_code_is_standard_library_only_and_makes_no_calls():
    import ccar_f.ts_4_6 as pkg
    for f in Path(pkg.__file__).parent.glob("*.py"):
        text = f.read_text(encoding="utf-8")
        for banned in ("import subprocess", "import socket", "urllib", "import requests", "http.client", "os.system", "import random", "anthropic", "open("):
            assert banned not in text, f"{f.name} uses {banned}"
