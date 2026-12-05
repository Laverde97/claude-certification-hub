"""TS 2.5 executable examples: built-in tool selection, Edit simulator, incremental exploration, wrapper tracing (teaching model)."""
from __future__ import annotations

import contextlib
import io
import sys

from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_2_5 import (explorer, ex1_select_search_tool, ex2_edit_and_fallback,  # noqa: E402
                           ex3_incremental_exploration, ex4_wrapper_modules, selector)
from ccar_f.ts_2_5.fixtures import EXPECTED_CALLERS, REPO, SETTINGS_WITH_REPEATS  # noqa: E402
from ccar_f.ts_2_5.repo import Repo, glob_to_regex  # noqa: E402

EXAMPLES = [ex1_select_search_tool, ex2_edit_and_fallback, ex3_incremental_exploration, ex4_wrapper_modules]
PATH = "config/service.ini"


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


def test_grep_searches_contents_and_glob_matches_paths():
    repo = Repo(dict(REPO))
    assert [(p, n) for p, n, _ in repo.grep(r"card declined")] == [("billing/charge.py", 7)]
    assert repo.glob("**/*.test.tsx") == ["web/Cart.test.tsx", "web/Checkout.test.tsx", "web/Header.test.tsx"]
    assert repo.glob("billing/*.py") == ["billing/__init__.py", "billing/charge.py", "billing/errors.py", "billing/refunds.py"]
    assert repo.glob("**/*card_declined*") == []          # a content question asked to Glob
    assert glob_to_regex("*.md").match("README.md") and not glob_to_regex("*.md").match("docs/setup.md")


def test_selector_follows_the_guide_rules():
    pick = lambda **g: selector.select_tool(selector.classify(g))["tool"]  # noqa: E731
    assert pick(asks_about="contents") == "Grep" and pick(asks_about="names") == "Glob"
    assert pick(asks_about="one-file") == "Read" and pick(asks_about="create") == "Write"
    assert pick(asks_about="change", anchor_unique=True) == "Edit"
    assert pick(asks_about="change", anchor_unique=False) == "Read + Write"
    assert pick(asks_about="command") == "Bash"


def test_default_tool_set_by_platform_follows_x14():
    d = selector.dedicated_search_tools
    assert d("linux") == set() and d("macos") == set() and d("wsl") == set()
    assert d("windows") == {"Glob"}
    assert d("linux", tools_option={"Grep"}) == {"Grep"}                    # --tools: exactly what is listed
    assert d("macos", allowed_tools_option={"Glob"}) == {"Grep", "Glob"}    # --allowedTools: naming either restores both
    assert d("linux", allowed_tools_option={"Read"}) == set()
    assert d("wsl", bash_removed=True) == {"Grep", "Glob"}
    assert d("linux", subagent_lists_without_bash={"Glob"}) == {"Glob"}
    assert selector.how_a_search_runs("linux", "Grep") == "Bash find/grep"


def test_edit_needs_a_unique_anchor_and_replace_all_changes_every_match():
    repo = Repo({PATH: SETTINGS_WITH_REPEATS}); repo.read(PATH)
    refused = repo.edit(PATH, "timeout = 30", "timeout = 60")
    assert refused["error"] == "not-unique" and refused["matches"] == 3 and repo.files[PATH] == SETTINGS_WITH_REPEATS
    assert repo.edit(PATH, "x = 1", "x = 2")["error"] == "not-found"
    assert repo.edit(PATH, "[replica]\ntimeout = 30", "[replica]\ntimeout = 60") == {"ok": True, "replaced": 1}
    assert repo.files[PATH].count("timeout = 60") == 1
    every = Repo({PATH: SETTINGS_WITH_REPEATS}); every.read(PATH)
    assert every.edit(PATH, "timeout = 30", "timeout = 60", replace_all=True)["replaced"] == 3


def test_read_rule_requires_a_full_read_and_new_files_are_exempt():
    repo = Repo({PATH: SETTINGS_WITH_REPEATS})
    assert repo.edit(PATH, "[cache]", "[c]")["error"] == "read-required"
    repo.read(PATH, 1, 4)
    assert repo.write(PATH, "x")["error"] == "read-required"     # a partial read does not satisfy the model's rule
    assert repo.write("config/new.ini", "[new]")["ok"]
    repo.read(PATH)
    assert repo.write(PATH, "x")["ok"]
    relaxed = Repo({PATH: SETTINGS_WITH_REPEATS}, read_rule="never")
    assert relaxed.edit(PATH, "[cache]", "[c]")["ok"]


def test_read_then_write_changes_only_the_intended_line_and_a_partial_read_loses_lines():
    fb = Repo({PATH: SETTINGS_WITH_REPEATS})
    sections = fb.read(PATH).split("\n\n")
    sections[1] = sections[1].replace("timeout = 30", "timeout = 60")
    assert fb.write(PATH, "\n\n".join(sections))["ok"]
    assert ex2_edit_and_fallback.changed_lines(SETTINGS_WITH_REPEATS, fb.files[PATH]) == ["-timeout = 30", "+timeout = 60"]
    bad = Repo({PATH: SETTINGS_WITH_REPEATS}, read_rule="never")
    bad.write(PATH, bad.read(PATH, 1, 4))
    assert len(SETTINGS_WITH_REPEATS.splitlines()) - len(bad.files[PATH].splitlines()) == 7


def test_incremental_exploration_reads_fewer_files_than_the_baseline_with_the_same_answer():
    inc, base = Repo(dict(REPO)), Repo(dict(REPO))
    a, b = explorer.trace_callers(inc, "charge_customer"), explorer.read_everything(base, "charge_customer")
    assert a["callers"] == b["callers"] == EXPECTED_CALLERS
    assert len(a["files_read"]) == 8 and len(b["files_read"]) == 19
    assert a["chars_read"] < b["chars_read"] and a["tool_calls"] == 15 and b["tool_calls"] == 19
    assert not set(a["files_read"]) & {"utils/money.py", "config/settings.py", "web/Cart.tsx"}


def test_incremental_is_not_always_cheaper_on_a_tiny_repository():
    tiny = {k: REPO[k] for k in ("billing/charge.py", "billing/__init__.py", "tests/test_charge.py")}
    a, b = explorer.trace_callers(Repo(dict(tiny)), "charge_customer"), explorer.read_everything(Repo(dict(tiny)), "charge_customer")
    assert a["chars_read"] == b["chars_read"] and a["tool_calls"] > b["tool_calls"]


def test_a_single_search_for_the_original_name_misses_wrapped_callers():
    naive = explorer.naive_callers(Repo(dict(REPO)), "charge_customer")
    assert naive == ["jobs/nightly.py::retry_failed", "tests/test_charge.py::test_charge_declined"]
    assert set(EXPECTED_CALLERS) - set(naive) == {"api/routes.py::post_checkout", "checkout/flow.py::finish_checkout", "payments/gateway.py::pay_invoice"}
    assert explorer.exported_names(REPO["billing/__init__.py"]) == ["charge_customer", "refund_order"]
    assert explorer.exported_names(REPO["payments/gateway.py"]) == ["pay_invoice", "take_payment"]
    assert explorer.trace_callers(Repo(dict(REPO)), "charge_customer")["names_searched"][:3] == ["charge_customer", "retry_failed", "take_payment"]


def test_non_call_mentions_are_not_reported_as_callers():
    callers = explorer.trace_callers(Repo(dict(REPO)), "charge_customer")["callers"]
    assert not any(c.startswith(("docs/", "legacy/", "billing/")) for c in callers)


def test_fixtures_contain_no_emails_or_home_paths():
    text = "".join(REPO.values()) + SETTINGS_WITH_REPEATS
    assert "@" not in text and "/home/" not in text and "/Users/" not in text


def test_examples_are_deterministic_and_print_their_claims():
    for m in EXAMPLES:
        assert run_main(m) == run_main(m)
    out1, out2, out3, out4 = (run_main(m) for m in EXAMPLES)
    assert "Glob **/*card_declined* -> []" in out1 and "linux, defaults" in out1 and "--allowedTools names Glob" in out1 and "dedicated=['Glob', 'Grep']" in out1 and "dedicated=[] grep via: Bash find/grep" in out1
    assert "'error': 'not-unique', 'matches': 3" in out2 and "6 changed lines" in out2 and "7 lines silently gone" in out2
    assert "files read         : 8 of 19" in out3 and "files read         : 19 of 19" in out3 and "same callers       : True" in out3
    assert "found 2 of 5" in out4 and "all expected callers found: True" in out4


def test_claims_made_by_exercise_solutions():
    # Intermediate 1: the repeated retries line is not unique, a longer anchor is
    repo = Repo({PATH: SETTINGS_WITH_REPEATS}); repo.read(PATH)
    assert repo.edit(PATH, "retries = 3", "retries = 5")["matches"] == 3
    assert repo.edit(PATH, "[cache]\ntimeout = 30\nretries = 3", "[cache]\ntimeout = 30\nretries = 5")["ok"]
    # Intermediate 2: ChargeDeclined is defined and raised in two files and nothing handles it
    r = Repo(dict(REPO))
    assert [(p, n) for p, n, _ in r.grep("ChargeDeclined")] == [("billing/charge.py", 1), ("billing/charge.py", 7), ("billing/errors.py", 1)]
    assert r.grep("except ChargeDeclined") == []
    # Advanced 1: callers of a wrapper, and a dynamic call that the name-based trace cannot see
    assert explorer.trace_callers(Repo(dict(REPO)), "pay_invoice")["callers"] == ["api/routes.py::post_checkout", "checkout/flow.py::finish_checkout"]
    files = dict(REPO)
    files["jobs/legacy_batch.py"] = ("import billing\n\ndef run_batch(rows):\n    send = getattr(billing, 'charge_' + 'customer')\n"
                                     "    return [send(r['customer'], r['cents']) for r in rows]\n")
    assert "jobs/legacy_batch.py::run_batch" not in explorer.trace_callers(Repo(dict(files)), "charge_customer")["callers"]
    assert [(p, n) for p, n, _ in Repo(dict(files)).grep(r"getattr\(")] == [("jobs/legacy_batch.py", 4)]
