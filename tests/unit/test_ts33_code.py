"""TS 3.3 executable examples: glob matcher, rule loader, rule versus subdirectory CLAUDE.md, diagnosis (teaching model)."""
from __future__ import annotations

import contextlib
import io
import sys

import pytest
from conftest import ROOT

sys.path.insert(0, str(ROOT / "shared" / "code"))

from ccar_f.ts_3_3 import ex1_glob, ex2_loader, ex3_compare, ex4_diagnosis  # noqa: E402
from ccar_f.ts_3_3.compare import (add_directory, billing_gaps, billing_tree, convention_files, coverage_gaps,  # noqa: E402
                                   rename_package, list_test_files, build_tests_tree, unneeded_load)
from ccar_f.ts_3_3.diagnose import diagnose  # noqa: E402
from ccar_f.ts_3_3.fixtures import BROKEN_RULES, REPO_FILES, SESSION, SHOP  # noqa: E402
from ccar_f.ts_3_3.globmatch import expand_braces, matches  # noqa: E402
from ccar_f.ts_3_3.rules import Session, applies, lint, monolith_tokens, parse_rule  # noqa: E402

EXAMPLES = [ex1_glob, ex2_loader, ex3_compare, ex4_diagnosis]


def run_main(module) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main([])
    return buf.getvalue()


@pytest.mark.parametrize("pattern,path,expected", [
    ("**/*.test.tsx", "Cart.test.tsx", True),                 # ** matches zero directories
    ("**/*.test.tsx", "src/cart/deep/Cart.test.tsx", True),
    ("**/*.test.tsx", "src/Cart.test.ts", False),
    ("**/*.test.tsx", "src/Cart.tsx", False),
    ("src/*.ts", "src/a.ts", True),
    ("src/*.ts", "src/a/b.ts", False),                         # * never crosses a directory
    ("*.md", "docs/guide.md", True),                           # no slash: anywhere under the base (documented)
    ("*.md", "README.md", True),
    ("/*.md", "README.md", True),                              # a leading slash anchors to the base (documented)
    ("/*.md", "docs/guide.md", False),
    ("src/components/*.tsx", "src/components/forms/Field.tsx", False),   # documented row
    ("src/**/*.{ts,tsx}", "src/a.tsx", True),
    ("src/**/*.{ts,tsx}", "src/a/b/c.ts", True),
    ("src/**/*.{ts,tsx}", "src/a/b/c.css", False),
    ("src/**/*.{ts,tsx}", "other/src/a.ts", False),            # anchored at the project root
    ("terraform/**/*", "terraform/main.tf", True),
    ("terraform/**/*", "terraform/a/b/c.tf", True),
    ("terraform/**/*", "terraform", False),
    ("terraform/**", "terraform/a/b.tf", True),
    ("a?c.py", "abc.py", True),
    ("a?c.py", "a/c.py", False),
    ("a.{ts", "a.ts", False),                                  # unbalanced brace is literal
    ("./src/**", "src/a.ts", False),                           # no normalisation
    ("/src/**", "src/a.ts", True),
])
def test_glob_cases(pattern, path, expected):
    assert matches(pattern, path) is expected


def test_brace_expansion_nests_and_keeps_unbalanced_braces():
    assert expand_braces("a.{ts,tsx}") == ["a.ts", "a.tsx"]
    assert expand_braces("{src,lib}/*.{js,{ts,tsx}}") == ["src/*.js", "src/*.ts", "src/*.tsx", "lib/*.js", "lib/*.ts", "lib/*.tsx"]
    assert expand_braces("a.{ts,tsx") == ["a.{ts,tsx"]
    assert expand_braces("plain") == ["plain"]


def test_brace_budget_makes_braces_literal():
    big = "".join("{a,b}" for _ in range(11))          # 2**11 = 2048 expansions, past the documented budget of 1,000
    assert expand_braces(big) == [big]
    assert len(expand_braces("".join("{a,b}" for _ in range(9)))) == 512


def test_paths_accepts_a_comma_separated_string_and_unparseable_frontmatter_leaves_the_rule_unscoped():
    r = parse_rule("r.md", "---\npaths: \"src/**/*.{ts,tsx}, db/*.sql\"\n---\nb")
    assert r.paths == ["src/**/*.{ts,tsx}", "db/*.sql"] and not [f for f in lint(r) if f.level != "info"]
    bad = parse_rule("r.md", "---\npaths: [\"src/**\"\n---\nb")
    assert bad.paths is None and bad.unparseable and applies(bad, "anything.txt")
    assert any(f.level == "error" and "does not parse" in f.message for f in lint(bad))
    assert not [f for f in lint(parse_rule("r.md", "---\npaths:\n  - \"/src/**\"\n---\nb")) if f.level != "info"]


def test_a_bash_read_loads_a_path_scoped_rule():
    s = Session(SHOP)
    s.launch()
    assert [x.path for x in s.touch("bash-read", "terraform/main.tf")] == [".claude/rules/terraform.md"]


def test_only_paths_is_read_from_a_rule():
    r = parse_rule("r.md", "---\npaths:\n  - \"a/**\"\n  - 'b/*.py'\nowner: web\n---\nbody\n")
    assert r.paths == ["a/**", "b/*.py"] and r.ignored_keys == ["owner"] and r.body == "body\n"
    assert parse_rule("r.md", "---\npaths: [\"x/**\", \"y/**\"]\n---\nb").paths == ["x/**", "y/**"]
    assert parse_rule("r.md", "no frontmatter").paths is None


def test_a_misspelled_key_makes_the_rule_unconditional():
    r = parse_rule("r.md", "---\npath:\n  - \"src/**\"\n---\nbody\n")
    assert r.paths is None and applies(r, "anything/at/all.txt")
    f = [x for x in lint(r) if x.level == "error"]
    assert f and "paths" in f[0].message and "loads at launch" in f[0].message


def test_launch_loads_only_unscoped_files():
    s = Session(SHOP)
    assert [x.path for x in s.launch()] == ["CLAUDE.md", ".claude/rules/security.md"]


def test_a_path_scoped_rule_loads_on_read_write_or_edit_of_a_match():
    for action in ("read", "write", "edit"):
        s = Session(SHOP)
        s.launch()
        assert [x.path for x in s.touch(action, "terraform/main.tf")] == [".claude/rules/terraform.md"]
    with pytest.raises(ValueError):
        Session(SHOP).touch("grep", "terraform/main.tf")


def test_overlapping_rules_both_load_and_a_loaded_rule_does_not_load_twice():
    s = Session(SHOP)
    s.launch()
    got = [x.path for x in s.touch("edit", "src/cart/Cart.test.tsx")]
    assert got == [".claude/rules/frontend/components.md", ".claude/rules/frontend/tsx-tests.md"]
    assert s.touch("edit", "src/cart/Cart.test.tsx") == []


def test_subdirectory_claude_md_loads_when_a_file_in_it_is_touched():
    s = Session(SHOP)
    s.launch()
    assert s.touch("edit", "README.md") == []
    assert [x.path for x in s.touch("read", "packages/billing/deep/x.py")] == ["packages/billing/CLAUDE.md"]


def test_example_2_totals_match_the_prose():
    s = Session(SHOP)
    s.launch()
    assert s.total() == 78 and monolith_tokens(SHOP) == 483
    for action, path in SESSION:
        s.touch(action, path)
    assert s.total() == 431 and s.total() < monolith_tokens(SHOP)
    docs = Session(SHOP)
    docs.launch()
    docs.touch("edit", "README.md")
    assert docs.total() == 78


def test_a_rule_needs_one_file_and_covers_a_new_directory_while_directory_files_leave_a_gap():
    rule, dirs = build_tests_tree("rule"), build_tests_tree("dirs")
    assert len(list_test_files(rule)) == len(list_test_files(dirs)) == 6
    assert len(convention_files(rule)) == 1 and len(convention_files(dirs)) == 6
    assert coverage_gaps(rule) == [] and coverage_gaps(dirs) == []
    assert coverage_gaps(add_directory(rule, "src/wishlist")) == []
    assert coverage_gaps(add_directory(dirs, "src/wishlist")) == ["src/wishlist/Wishlist.test.tsx"]


def test_directory_files_load_test_conventions_when_only_components_are_edited():
    assert unneeded_load(build_tests_tree("rule")) == 0
    assert unneeded_load(build_tests_tree("dirs")) == 378


def test_package_conventions_are_covered_by_either_design_but_only_the_directory_file_survives_a_rename():
    for design in ("rule", "dirs"):
        assert billing_gaps(billing_tree(design), "packages/billing") == []
    moved_rule = rename_package(billing_tree("rule"), "packages/billing", "packages/payments")
    moved_dir = rename_package(billing_tree("dirs"), "packages/billing", "packages/payments")
    assert len(billing_gaps(moved_rule, "packages/payments")) == 3 and billing_gaps(moved_dir, "packages/payments") == []


def test_diagnosis_cases():
    out = [diagnose(c["case"], c["text"], REPO_FILES, c["intended"]) for c in BROKEN_RULES]
    glob, key, base, dot, brace, bad, ok = out
    assert (glob.matched_intended, glob.suggestion[0]) == (0, "src/**/*.test.tsx")
    assert key.loads_at_launch and key.matched_repo == len(REPO_FILES) and key.suggestion is None
    assert (base.matched_intended, base.suggestion[0]) == (0, "src/**/*.tsx")
    assert (dot.matched_intended, dot.suggestion[0]) == (0, "terraform/**/*")
    assert brace.matched_intended == 0 and brace.suggestion[0] == "src/**/*.{ts,tsx}"
    assert bad.loads_at_launch and bad.matched_repo == len(REPO_FILES) and bad.suggestion is None
    assert ok.matched_intended == ok.intended == 3 and ok.suggestion is None


@pytest.mark.parametrize("module", EXAMPLES, ids=lambda m: m.__name__.split(".")[-1])
def test_examples_run_and_are_deterministic(module):
    first = run_main(module)
    assert first and first == run_main(module)


# ---- claims made by the exercise solutions ---------------------------------------------------------------------------------
def test_exercise_basic_1_three_rule_files():
    a = parse_rule("a.md", "---\npaths:\n  - \"terraform/**/*\"\n---\n# Infrastructure\n- Tag every resource.\n")
    b = parse_rule("b.md", "# Style\n- Prefer small functions.\n")
    c = parse_rule("c.md", "---\nglobs:\n  - \"**/*.sql\"\n---\n# SQL\n- Use lower-case keywords.\n")
    assert a.paths == ["terraform/**/*"] and b.paths is None and c.paths is None
    assert applies(c, "web/src/App.tsx") and not applies(a, "web/src/App.tsx")
    assert any(f.level == "error" and f.field == "globs" for f in lint(c))


def test_exercise_basic_2_matches():
    assert matches("terraform/**/*", "terraform/main.tf") and matches("terraform/**/*", "terraform/modules/net/vpc.tf")
    assert not matches("terraform/**/*", "infra/terraform/main.tf")
    assert matches("db/migrations/*.sql", "db/migrations/2024_add_index.sql")
    assert not matches("db/migrations/*.sql", "db/migrations/archive/old.sql")
    assert matches("db/migrations/**/*.sql", "db/migrations/archive/old.sql")


def test_exercise_int_1_token_table():
    s = Session(SHOP)
    s.launch()
    totals = []
    for action, path in SESSION:
        s.touch(action, path)
        totals.append(s.total())
    assert totals == [156, 231, 291, 360, 360, 431, 431]


def test_exercise_int_2_globs():
    cases = [("**/Dockerfile", ["Dockerfile", "services/api/Dockerfile"], ["Dockerfile.dev"]),
             ("src/**/*.{ts,tsx}", ["src/index.ts", "src/ui/forms/Field.tsx"], ["src/ui/forms/Field.css", "tests/src/Field.tsx"]),
             ("**/*_test.go", ["server_test.go", "pkg/store/store_test.go"], ["pkg/store/store.go"]),
             (".github/workflows/*.{yml,yaml}", [".github/workflows/ci.yml", ".github/workflows/ci.yaml"], [".github/workflows/old/ci.yml"]),
             ("**/fixtures/**", ["fixtures/a.json", "src/cart/fixtures/deep/b.json"], ["src/cart/fixtures"])]
    for pattern, yes, no in cases:
        assert all(matches(pattern, p) for p in yes), pattern
        assert not any(matches(pattern, p) for p in no), pattern


def test_exercise_int_3_migrations_glob_reaches_both_places():
    assert matches("**/migrations/*.sql", "db/migrations/2024_add_index.sql")
    assert matches("**/migrations/*.sql", "services/orders/migrations/0001_init.sql")


def test_a_rule_that_matches_zero_repository_files_is_found_by_the_check():
    stale = parse_rule("r.md", "---\npaths:\n  - \"packages/search/**\"\n---\nx\n")
    tree = ["packages/search-api/app.py", "packages/search-ui/App.tsx"]
    assert [p for p in tree if applies(stale, p)] == []
