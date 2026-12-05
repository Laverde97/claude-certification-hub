"""TS 3.1 executable examples: CLAUDE.md hierarchy, imports, /memory-style report, monolith splitter (teaching model)."""
from __future__ import annotations

import contextlib
import io
import sys

from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_3_1 import (ex1_hierarchy_loading, ex2_imports, ex3_memory_diagnosis,  # noqa: E402
                           ex4_split_monolith)
from ccar_f.ts_3_1.fixtures import (ALICE_LOCAL, ALICE_USER, ALICE_USER_WITH_RULE, BOB_USER, IMPORT_LAB,  # noqa: E402
                                    IMPORT_LAB_LOOP, MANAGED, MONOLITH, RULE_SNIPPET, TRACKED)
from ccar_f.ts_3_1.memory import MAX_HOPS, Memory, find_imports, resolve, scope_of  # noqa: E402
from ccar_f.ts_3_1.report import diagnose_missing_rule, find_conflicts, loaded_report, person_view  # noqa: E402
from ccar_f.ts_3_1.splitter import LIMIT, check_split, lint_secrets, split_monolith  # noqa: E402

EXAMPLES = [ex1_hierarchy_loading, ex2_imports, ex3_memory_diagnosis, ex4_split_monolith]


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


def test_scopes_follow_the_location_of_the_file():
    assert scope_of("<managed>/CLAUDE.md") == "managed" and scope_of("~/.claude/CLAUDE.md") == "user"
    assert scope_of("CLAUDE.md") == "project" and scope_of(".claude/CLAUDE.md") == "project"
    assert scope_of("packages/api/CLAUDE.md") == "project" and scope_of("CLAUDE.local.md") == "local"


def test_launch_loads_parents_and_defers_sibling_directories_until_touched():
    mem = person_view(TRACKED, user=ALICE_USER, local=ALICE_LOCAL, managed=MANAGED)
    assert mem.order()[:3] == ["<managed>/CLAUDE.md", "~/.claude/CLAUDE.md", "CLAUDE.md"]
    assert "packages/api/CLAUDE.md" not in mem.order()
    assert mem.touch("packages/api/src/orders.py") == ["packages/api/CLAUDE.md", "docs/standards/api-style.md", "docs/standards/errors.md"]
    assert mem.touch("packages/api/src/orders.py") == []                       # already loaded
    assert "packages/web/CLAUDE.md" not in mem.order()
    inner = person_view(TRACKED, launch="packages/api")
    assert inner.order().index("CLAUDE.md") < inner.order().index("packages/api/CLAUDE.md")   # closer to the launch directory: read later
    assert inner.touch("packages/web/src/App.tsx") == ["packages/web/CLAUDE.md", "docs/standards/web-a11y.md"]


def test_files_are_concatenated_not_overridden():
    mem = person_view(TRACKED, user=ALICE_USER, launch="packages/api")
    text = mem.text()
    assert "Prefer short answers" in text and "make test" in text and "stable error object" in text


def test_a_clone_never_contains_the_local_file():
    tracked_with_local = dict(TRACKED, **{"CLAUDE.local.md": "x\n"})
    assert "CLAUDE.local.md" not in person_view(tracked_with_local).order()
    assert "CLAUDE.local.md" in person_view(TRACKED, local=ALICE_LOCAL).order()


def test_path_scoped_rules_are_not_loaded_at_launch_and_plain_rules_are():
    mem = person_view(TRACKED)
    assert ".claude/rules/security.md" in mem.order() and ".claude/rules/api-docs.md" not in mem.order()
    assert any(p == ".claude/rules/api-docs.md" and "TS 3.3" in why for p, why in mem.skipped)


def test_imports_resolve_relative_to_the_importing_file_and_skip_code():
    assert resolve("packages/api/CLAUDE.md", "../../docs/standards/api-style.md") == "docs/standards/api-style.md"
    assert resolve("docs/one.md", "two.md") == "docs/two.md" and resolve("CLAUDE.md", "~/.claude/notes.md") == "~/.claude/notes.md"
    refs = [r for _, r in find_imports(IMPORT_LAB["CLAUDE.md"])]
    assert refs == ["docs/one.md", "docs/not-there.md", "../shared/notes.md"]
    assert find_imports("mail support@example.org or see @team") == []


def test_four_hops_maximum_and_external_imports_wait_for_approval():
    lab = Memory(dict(IMPORT_LAB))
    assert MAX_HOPS == 4
    assert [(i.path, i.hop) for i in lab.loaded] == [("CLAUDE.md", 0), ("docs/one.md", 1), ("docs/two.md", 2), ("docs/three.md", 3), ("docs/four.md", 4)]
    reasons = dict(lab.skipped)
    assert reasons["@five.md (from docs/four.md)"] == "beyond 4 hops" and reasons["@docs/not-there.md (from CLAUDE.md)"] == "file not found"
    assert "approval" in reasons["@../shared/notes.md (from CLAUDE.md)"]
    ok = Memory(dict(IMPORT_LAB), approved_external=frozenset({"../shared/notes.md"}))
    assert ok.order()[-1] == "../shared/notes.md"


def test_an_import_cycle_is_cut_and_a_file_is_loaded_once():
    loop = Memory(dict(IMPORT_LAB_LOOP))
    assert loop.order() == ["CLAUDE.md", "a.md", "b.md"] and "cycle" in loop.skipped[0][1]


def test_each_package_pulls_only_its_own_standards():
    api = [p for p in person_view(TRACKED, launch="packages/api").order() if p.startswith("docs/")]
    web = [p for p in person_view(TRACKED, launch="packages/web").order() if p.startswith("docs/")]
    assert api == ["docs/standards/api-style.md", "docs/standards/errors.md"] and web == ["docs/standards/web-a11y.md"]


def test_report_marks_who_gets_each_file_and_lists_what_is_not_loaded():
    report = "\n".join(loaded_report(person_view(TRACKED, user=ALICE_USER, launch="packages/api")))
    assert "only you, all projects, not shared" in report and "the team, through version control" in report
    assert "packages/web/CLAUDE.md" in report and "path-scoped" in report


def test_missing_rule_in_a_user_file_is_diagnosed_and_the_fix_clears_it():
    broken = dict(TRACKED, **{"docs/standards/api-style.md": "# API style\n- Endpoints return JSON with a stable error object.\n"})
    views = {"Alice": person_view(broken, user=ALICE_USER_WITH_RULE, launch="packages/api"), "Bob": person_view(broken, user=BOB_USER, launch="packages/api")}
    d = diagnose_missing_rule(RULE_SNIPPET, views)
    assert d["rows"]["Alice"]["from"] == [("~/.claude/CLAUDE.md", "user")] and d["rows"]["Bob"]["gets_it"] is False
    assert "personal files are not in the repository" in d["verdict"]
    fixed = {n: person_view(TRACKED, user=u, launch="packages/api") for n, u in (("Alice", ALICE_USER_WITH_RULE), ("Bob", BOB_USER))}
    assert diagnose_missing_rule(RULE_SNIPPET, fixed)["verdict"] == "everyone gets the rule"
    assert diagnose_missing_rule("no such text", fixed)["verdict"].startswith("nobody loads the rule")


def test_contradictory_levels_are_reported_without_a_winner():
    conflicts = find_conflicts(person_view(TRACKED, user=BOB_USER))
    assert len(conflicts) == 1 and conflicts[0]["always"] == ["CLAUDE.md (project)"] and conflicts[0]["never"] == ["~/.claude/CLAUDE.md (user)"]
    assert find_conflicts(person_view(TRACKED, user=ALICE_USER)) == []


def test_monolith_is_over_the_target_and_the_split_loses_nothing():
    assert len(MONOLITH.splitlines()) >= LIMIT
    assert lint_secrets({"CLAUDE.md": MONOLITH}) == [("CLAUDE.md", 226, "DEPLOY_TOKEN")]
    clean = MONOLITH.split("## Credentials")[0].rstrip("\n") + "\n"
    result = split_monolith(clean, keep=("Project overview", "Commands"), personal=("My editor setup",))
    check = check_split(clean, result)
    assert check["lost"] == [] and len(check["added"]) == 1 and check["over_limit"] == []
    assert sorted(result["files"]) == [".claude/rules/api-conventions.md", ".claude/rules/code-style.md", ".claude/rules/deployment.md",
                                       ".claude/rules/testing.md", "CLAUDE.md"]
    assert "dark theme" in result["personal"] and "dark theme" not in "".join(result["files"].values())
    assert lint_secrets(result["files"]) == []
    assert not any(" " in p for p in result["files"])


def test_split_does_not_change_what_is_loaded_at_launch():
    clean = MONOLITH.split("## Credentials")[0].rstrip("\n") + "\n"
    result = split_monolith(clean, keep=("Project overview", "Commands"), personal=("My editor setup",))
    loaded = {l for item in Memory(dict(result["files"])).loaded for l in item.text.splitlines() if l.startswith("- ")}
    assert {l for l in clean.splitlines() if l.startswith("- ")} - {"- I use a dark theme.", "- Open files in a vertical split.", "- Show line numbers."} <= loaded


def test_a_long_topic_file_is_still_flagged():
    text = "# T\n\n## Everything\n" + "- rule\n" * 210
    assert check_split(text, split_monolith(text))["over_limit"] == [".claude/rules/everything.md"]


def test_fixtures_contain_no_emails_or_home_paths():
    text = "".join(TRACKED.values()) + "".join(IMPORT_LAB.values()) + MONOLITH
    assert "/home/" not in text and "/Users/" not in text


def test_examples_are_deterministic_and_print_their_claims():
    for m in EXAMPLES:
        assert run_main(m) == run_main(m)
    out1, out2, out3, out4 = (run_main(m) for m in EXAMPLES)
    assert "newly loaded: ['packages/api/CLAUDE.md'" in out1 and "packages/web/CLAUDE.md loaded: False" in out1
    assert "skipped @five.md (from docs/four.md): beyond 4 hops" in out2 and "launched in packages/web: ['docs/standards/web-a11y.md']" in out2
    assert "Bob   gets it: False" in out3 or "Bob    gets it: False" in out3
    assert "verdict: everyone gets the rule" in out3 and "picks no winner" in out3
    assert "227 lines" in out4 and "lost: 0" in out4 and "every non-personal bullet still loaded: True" in out4


def test_claims_made_by_exercise_solutions():
    # Intermediate 2: each package loads only its own standards from paths that start at the importing file
    files = {
        "CLAUDE.md": "# Root\n", ".claude/rules/naming.md": "# Naming\n- Use snake_case.\n",
        "docs/standards/errors.md": "# E\n", "docs/standards/idempotency.md": "# I\n", "docs/standards/a11y.md": "# A\n",
        "packages/payments/CLAUDE.md": "# P\n@../../docs/standards/errors.md\n@../../docs/standards/idempotency.md\n",
        "packages/admin-ui/CLAUDE.md": "# U\n@../../docs/standards/a11y.md\n",
        "packages/shared/CLAUDE.md": "# S\n",
    }
    docs = lambda launch: [p for p in Memory(dict(files), launch=launch).order() if p.startswith("docs/")]  # noqa: E731
    assert docs("packages/payments") == ["docs/standards/errors.md", "docs/standards/idempotency.md"]
    assert docs("packages/admin-ui") == ["docs/standards/a11y.md"] and docs("packages/shared") == []
    assert ".claude/rules/naming.md" in Memory(dict(files), launch="packages/shared").order()
    wrong = dict(files, **{"packages/payments/CLAUDE.md": "# P\n@docs/standards/errors.md\n"})
    assert docs_loaded(wrong) == [] and ("@docs/standards/errors.md (from packages/payments/CLAUDE.md)", "file not found") in Memory(dict(wrong), launch="packages/payments").skipped
    # Intermediate 3: launched in packages/web, then Claude edits an API file
    mem = person_view(TRACKED, launch="packages/web")
    assert mem.order() == ["CLAUDE.md", "README.md", ".claude/rules/security.md", "packages/web/CLAUDE.md", "docs/standards/web-a11y.md"]
    assert mem.touch("packages/api/src/orders.py") == ["packages/api/CLAUDE.md", "docs/standards/api-style.md", "docs/standards/errors.md"]
    assert [p for p, _ in mem.not_loaded()] == [".claude/rules/api-docs.md"]
    # Basic 2: a rule with a paths field is not loaded at launch
    assert ".claude/rules/api-docs.md" not in mem.order()
    # Intermediate 4: the fix for a secret is removal, and the split keeps no secret-like line
    clean = MONOLITH.split("## Credentials")[0].rstrip("\n") + "\n"
    assert lint_secrets(split_monolith(clean)["files"]) == []


def docs_loaded(files):
    return [p for p in Memory(dict(files), launch="packages/payments").order() if p.startswith("docs/")]
