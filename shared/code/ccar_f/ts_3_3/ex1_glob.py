"""Example 1 — a glob matcher: `**`, `*`, braces, and the cases that surprise people.

Run: python3 -m ccar_f.ts_3_3.ex1_glob
"""
from __future__ import annotations

import sys

from .globmatch import expand_braces, matches

CASES: list[tuple[str, str]] = [
    ("**/*.test.tsx", "Cart.test.tsx"),
    ("**/*.test.tsx", "src/cart/Cart.test.tsx"),
    ("**/*.test.tsx", "src/cart/Cart.test.ts"),
    ("**/*.test.tsx", "src/cart/Cart.tsx"),
    ("src/*.test.tsx", "src/Cart.test.tsx"),
    ("src/*.test.tsx", "src/cart/Cart.test.tsx"),
    ("src/**/*.{ts,tsx}", "src/index.ts"),
    ("src/**/*.{ts,tsx}", "src/ui/forms/Field.tsx"),
    ("src/**/*.{ts,tsx}", "src/ui/forms/Field.css"),
    ("src/**/*.{ts,tsx}", "tests/src/Field.tsx"),
    ("terraform/**/*", "terraform/main.tf"),
    ("terraform/**/*", "terraform/modules/net/vpc.tf"),
    ("terraform/**/*", "terraform"),
    ("terraform/**/*", "infra/terraform/main.tf"),
    ("src/components/*.tsx", "src/components/Button.tsx"),
    ("src/components/*.tsx", "src/components/forms/Field.tsx"),
    ("*.md", "README.md"),
    ("*.md", "docs/guide.md"),
    ("/*.md", "README.md"),
    ("/*.md", "docs/guide.md"),
    ("db/migrations/20??_*.sql", "db/migrations/2024_add_index.sql"),
    ("src/**/*.{ts,tsx", "src/index.ts"),
    ("./src/**/*.ts", "src/index.ts"),
    ("/src/**/*.ts", "src/index.ts"),
]


def main(argv: list[str]) -> None:
    print("== brace expansion")
    for p in ("src/**/*.{ts,tsx}", "{src,lib}/**/*.{js,{ts,tsx}}", "src/**/*.{ts,tsx"):
        print(f"  {p:34} -> {expand_braces(p)}")
    print("== which paths does each pattern match")
    last = None
    for pattern, path in CASES:
        if pattern != last:
            print(f"  {pattern}")
            last = pattern
        print(f"      {'match   ' if matches(pattern, path) else 'no match'}  {path}")


if __name__ == "__main__":
    main(sys.argv[1:])
