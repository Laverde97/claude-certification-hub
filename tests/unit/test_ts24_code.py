"""TS 2.4 executable examples: MCP configuration resolver, secret lint, discovery, resource catalogue (teaching model)."""
from __future__ import annotations

import contextlib
import io
import json
import sys

from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_2_4 import (decision, discovery, ex1_config_resolution, ex2_secret_lint,  # noqa: E402
                           ex3_discovery_and_descriptions, ex4_resources_and_choice, resources)
from ccar_f.ts_2_4.config import expand, lint_secrets, needs_approval, resolve  # noqa: E402
from ccar_f.ts_2_4.fixtures import FAKE_ENV, LEAKY_PROJECT_MCP_JSON, PROJECT_MCP_JSON, USER_CONFIG  # noqa: E402

EXAMPLES = [ex1_config_resolution, ex2_secret_lint, ex3_discovery_and_descriptions, ex4_resources_and_choice]


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


def test_expansion_supports_default_and_reports_unset_variables():
    assert expand("Bearer ${ISSUES_TOKEN}", FAKE_ENV) == ("Bearer test-token-not-real", [])
    assert expand("${DOCS_ROOT:-./docs}", FAKE_ENV) == ("./docs", [])
    assert expand("${DOCS_ROOT:-./docs}", {"DOCS_ROOT": "/srv"}) == ("/srv", [])
    assert expand("${MISSING}", {}) == ("${MISSING}", ["MISSING"])


def test_project_scope_wins_a_name_clash_and_unset_variable_makes_server_unavailable():
    r = resolve(PROJECT_MCP_JSON, USER_CONFIG, FAKE_ENV)
    assert r["servers"]["issues"]["scope"] == "project" and r["servers"]["issues"]["shadowed"] == ["user"]
    assert r["servers"]["issues"]["config"]["url"] == "https://issues.example.org/mcp"
    assert r["servers"]["scratch-db"]["scope"] == "user"
    assert r["unavailable"] == {"docs": ["DOCS_API_KEY"]}
    full = resolve(PROJECT_MCP_JSON, USER_CONFIG, {**FAKE_ENV, "DOCS_API_KEY": "x"})
    assert full["unavailable"] == {} and sorted(full["servers"]) == ["deploys", "docs", "issues", "scratch-db"]
    assert full["servers"]["docs"]["config"]["args"] == ["--root", "./docs"]


def test_expansion_covers_url_headers_args_and_env():
    env = {"HOST": "h.example.org", "T": "t"}
    server = {"command": "c-${T}", "args": ["${T}"], "env": {"K": "${T}"}, "url": "https://${HOST}/m", "headers": {"A": "${T}"}}
    out = resolve({"mcpServers": {"s": server}}, {}, env)["servers"]["s"]["config"]
    assert out == {"command": "c-t", "args": ["t"], "env": {"K": "t"}, "url": "https://h.example.org/m", "headers": {"A": "t"}}


def test_approval_only_for_project_scope_in_interactive_sessions():
    assert needs_approval("project", True) and not needs_approval("project", False)
    assert not needs_approval("user", True)


def test_lint_flags_literals_and_accepts_placeholders():
    findings = lint_secrets(LEAKY_PROJECT_MCP_JSON)
    assert len(findings) == 4 and all("literal-" not in f for f in findings)
    assert lint_secrets(PROJECT_MCP_JSON) == []
    assert lint_secrets({"mcpServers": {"x": {"env": {"DEPLOY_REGION": "eu-west"}}}}) == []
    # a default inside a reference to a secret-looking field is a literal in disguise
    assert len(lint_secrets({"mcpServers": {"x": {"env": {"API_KEY": "${API_KEY:-dev-key}"}, "args": ["--token=${T:-abc}"]}}})) == 2
    assert lint_secrets({"mcpServers": {"x": {"env": {"API_KEY": "${API_KEY}", "REGION": "${R:-eu}"}}}}) == []


def test_fixtures_contain_no_real_secret_shapes_or_home_paths():
    text = json.dumps([PROJECT_MCP_JSON, USER_CONFIG, LEAKY_PROJECT_MCP_JSON, FAKE_ENV])
    assert "/home/" not in text and "/Users/" not in text and "@example" not in text.replace("***@", "")


def test_discovery_lists_all_servers_and_deferral_hides_only_descriptions():
    r = resolve(PROJECT_MCP_JSON, USER_CONFIG, {**FAKE_ENV, "DOCS_API_KEY": "x"})
    full, deferred = discovery.discover(r), discovery.discover(r, deferred=True)
    assert [t["name"] for t in full] == [t["name"] for t in deferred]
    assert all(t["description"] is None for t in deferred) and all(t["description"] for t in full)
    assert {t["name"].split("__")[1] for t in full} == set(r["servers"])
    assert discovery.tool_name("issues", "get_issue") == "mcp__issues__get_issue"
    unavailable = resolve(PROJECT_MCP_JSON, USER_CONFIG, FAKE_ENV)
    assert not any("__docs__" in t["name"] for t in discovery.discover(unavailable))


def test_example3_prints_the_code_task_going_to_grep():
    assert "detailed, code task   -> Grep" in run_main(ex3_discovery_and_descriptions)


def test_allow_patterns():
    assert discovery.allowed("mcp__issues__get_issue", ["mcp__issues__*"])
    assert not discovery.allowed("mcp__docs__find_page", ["mcp__issues__*"])
    assert not discovery.allowed("mcp__issues__get_issue", [])


def test_detailed_description_changes_the_preference_away_from_the_builtin():
    from ccar_f.ts_2_4.ex3_discovery_and_descriptions import DETAILED, GREP, MINIMAL, TASK
    assert discovery.prefer(TASK, {"Grep": GREP, "mcp__issues__search_issues": MINIMAL}) == "Grep"
    assert discovery.prefer(TASK, {"Grep": GREP, "mcp__issues__search_issues": DETAILED}) == "mcp__issues__search_issues"
    # a code-search task still goes to Grep: the description also says what the tool is NOT for
    assert discovery.prefer("search source code for a regular expression", {"Grep": GREP, "mcp__issues__search_issues": DETAILED}) == "Grep"


def test_catalogue_gives_the_same_answer_in_fewer_calls():
    a, b = resources.IssueServer(), resources.IssueServer()
    explored, catalogued = resources.answer_by_exploring(a, "checkout"), resources.answer_from_catalogue(b, "checkout")
    assert explored == catalogued and [i["id"] for i in explored] == ["ISS-101", "ISS-103", "ISS-108"]
    assert len(a.calls) == 13 and len(b.calls) == 4 and b.calls[0] == "resources/list"
    assert resources.catalogue_size() > 0


def test_resource_read_of_an_unlisted_uri_is_a_structured_error():
    r = resources.IssueServer().resources_read("issues://ISS-999")
    assert r["isError"] and r["isRetryable"] is False and r["errorCategory"] == "validation"
    assert resources.IssueServer().resources_templates_list() == [{"uriTemplate": "issues://{id}", "name": "issue"}]


def test_decision_helper():
    assert decision.choose_server(dict(standard_integration=True, community_server_exists=True, team_specific_workflow=False))["choice"] == "community"
    assert decision.choose_server(dict(standard_integration=False, community_server_exists=False, team_specific_workflow=True))["choice"] == "custom"
    assert decision.choose_server(dict(standard_integration=True, community_server_exists=False, team_specific_workflow=False))["choice"].startswith("custom")
    assert decision.choose_server(dict(standard_integration=True, community_server_exists=True, team_specific_workflow=True))["choice"] == "custom"


def test_examples_are_deterministic_and_print_their_claims():
    for m in EXAMPLES:
        assert run_main(m) == run_main(m)
    assert "13 calls" in run_main(ex4_resources_and_choice) and "4 calls" in run_main(ex4_resources_and_choice)
    assert "asks first: True" in run_main(ex1_config_resolution)
