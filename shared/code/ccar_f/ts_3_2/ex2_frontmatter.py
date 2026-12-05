"""Example 2 — validate frontmatter, fill in $ARGUMENTS, and compare the two readings of allowed-tools.

Run: python3 -m ccar_f.ts_3_2.ex2_frontmatter
"""
from __future__ import annotations

import sys

from .fixtures import BAD_SKILLS, WORLD
from .frontmatter import split_frontmatter, substitute, tool_decision, uses_arguments, validate
from .registry import classify


def lint(path: str, text: str) -> None:
    fields, body, problems = split_frontmatter(text)
    kind = classify(path)[1]
    issues = problems + validate(fields, body, kind)
    print(f"  {path}: {'ok' if not [i for i in issues if i.level != 'info'] else 'problems'}")
    for i in issues:
        print(f"      {i.level:7} {i.field}: {i.message}")


def invoke(path: str, arguments: str) -> None:
    fields, body, _ = split_frontmatter(WORLD.get(path) or BAD_SKILLS[path])
    shown = f"/{classify(path)[0]} {arguments}".rstrip()
    if uses_arguments(body) and not arguments.strip():
        print(f"  {shown} -> not run: arguments needed, hint shown: {fields.get('argument-hint', '(no hint: the developer is not told what to type)')}")
        return
    text, missing = substitute(body, arguments)
    print(f"  {shown} -> {text.strip()!r}" + (f"  (unfilled: {missing})" if missing else ""))


def main(argv: list[str]) -> None:
    print("== a good skill and a legacy command, and the files with problems")
    for path in (".claude/skills/fix-issue/SKILL.md", ".claude/commands/triage.md", *BAD_SKILLS):
        lint(path, WORLD.get(path) or BAD_SKILLS[path])
    print("== invoking with and without arguments")
    invoke(".claude/skills/fix-issue/SKILL.md", "")
    invoke(".claude/skills/fix-issue/SKILL.md", "4821")
    invoke(".claude/skills/audit-codebase/SKILL.md", "packages/api extra")
    invoke(".claude/commands/deploy-notes.md", "2.4.0")
    print("== a body with no placeholder: the input is appended, not dropped")
    invoke(".claude/skills/hint-without-use/SKILL.md", "src/api")
    print("== allowed-tools on fix-issue (allowed-tools: Read, Edit, Bash), deny rule on Bash, default = ask")
    fields = split_frontmatter(WORLD[".claude/skills/fix-issue/SKILL.md"])[0]
    print(f"  {'tool':8} {'the guide reads it as':26} what current documentation says")
    for tool in ("Edit", "Write", "Bash"):
        deny = frozenset({"Bash"})
        print(f"  {tool:8} {tool_decision(fields, tool, 'guide', deny):26} {tool_decision(fields, tool, 'docs', deny)}")
    fields2 = dict(fields, **{"disallowed-tools": ["Write"]})
    print(f"  with disallowed-tools: Write -> Write is {tool_decision(fields2, 'Write', 'docs')}")


if __name__ == "__main__":
    main(sys.argv[1:])
