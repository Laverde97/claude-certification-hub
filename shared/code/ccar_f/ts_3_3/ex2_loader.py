"""Example 2 — which rules are in context after each file Claude touches, against an always-loaded monolith.

Run: python3 -m ccar_f.ts_3_3.ex2_loader
"""
from __future__ import annotations

import sys

from .fixtures import SESSION, SHOP
from .rules import Session, lint, monolith_tokens, parse_rule


def main(argv: list[str]) -> None:
    print("== the rule files")
    for p in sorted(SHOP):
        if p.startswith(".claude/rules/"):
            r = parse_rule(p, SHOP[p])
            scope = r.paths if r.paths is not None else "no paths: loads at launch"
            print(f"  {p:42} {scope}")
            for f in lint(r):
                if f.level != "info":
                    print(f"      {f.level}: {f.message}")
    s = Session(SHOP)
    mono = monolith_tokens(SHOP)
    print(f"== the same instructions in one always-loaded file: {mono} tokens in every session")
    print("== launch")
    for x in s.launch():
        print(f"  + {x.path:42} {x.kind:24} {x.tokens:4} tokens   [{x.trigger}]")
    print(f"  in context: {s.total()} tokens")
    for action, path in SESSION:
        print(f"== Claude will {action} {path}")
        new = s.touch(action, path)
        for x in new:
            print(f"  + {x.path:42} {x.kind:24} {x.tokens:4} tokens")
        if not new:
            print("  nothing new loads")
        print(f"  in context: {s.total()} tokens ({s.total() * 100 // mono} % of the monolith)")
    docs = Session(SHOP)
    docs.launch()
    docs.touch("edit", "README.md")
    print(f"== a session that only edits README.md: {docs.total()} tokens, against {mono} for the monolith")


if __name__ == "__main__":
    main(sys.argv[1:])
