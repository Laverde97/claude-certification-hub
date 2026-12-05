"""Synthetic project trees. Nothing is read from disk; every file is a plain string (a dict of project-relative path to text).

All sizes are made up: the proportions are the lesson, not the numbers.
"""
from __future__ import annotations

SHOP: dict[str, str] = {
    "CLAUDE.md": (
        "# Shop repository\n"
        "- Run tests with make test; lint with make lint.\n"
        "- Squash fixup commits before opening a pull request.\n"
    ),
    ".claude/rules/security.md": (
        "# Security\n"
        "- Never log customer card data or full email addresses.\n"
        "- Read secrets from the environment; never write one into a file.\n"
        "- Every new endpoint states which role may call it.\n"
    ),
    ".claude/rules/frontend/components.md": (
        "---\n"
        "paths:\n"
        "  - \"src/**/*.{ts,tsx}\"\n"
        "---\n"
        "# Components\n"
        "- One exported component per file; the file is named after it.\n"
        "- Props are a named type, never an inline object type.\n"
        "- Data fetching lives in hooks, not in the component body.\n"
        "- Every interactive element is reachable by keyboard.\n"
        "- Prefer composition to a boolean prop that switches the layout.\n"
    ),
    ".claude/rules/frontend/tsx-tests.md": (
        "---\n"
        "paths:\n"
        "  - \"**/*.test.tsx\"\n"
        "---\n"
        "# Component tests\n"
        "- Query by role or label, never by CSS class.\n"
        "- One behaviour per test; the name says what the user sees.\n"
        "- Mock the network at the boundary with the shared test server.\n"
        "- No snapshot of a whole page; assert the part that matters.\n"
        "- Clean up timers and subscriptions in afterEach.\n"
    ),
    ".claude/rules/api-python.md": (
        "---\n"
        "paths:\n"
        "  - \"packages/api/**/*.py\"\n"
        "---\n"
        "# API code\n"
        "- Handlers are thin: validate, call a service, map errors to one status.\n"
        "- Every public endpoint has a docstring that lists its error codes.\n"
        "- Type-annotate every function that crosses a module boundary.\n"
        "- Use the shared Money type, never a bare float, for prices.\n"
    ),
    ".claude/rules/terraform.md": (
        "---\n"
        "paths: [\"terraform/**/*\"]\n"
        "---\n"
        "# Infrastructure\n"
        "- Every resource carries the owner and cost-centre tags.\n"
        "- No inline credentials; use the secret store reference.\n"
        "- Run a plan and paste its summary into the pull request.\n"
        "- Modules are versioned; never point at a branch.\n"
    ),
    ".claude/rules/migrations.md": (
        "---\n"
        "paths:\n"
        "  - \"db/migrations/*.sql\"\n"
        "---\n"
        "# Migrations\n"
        "- A migration is reversible, or says in a comment why it cannot be.\n"
        "- Never rename a column in one step; add, backfill, switch, drop.\n"
        "- Large backfills run in batches with a pause between them.\n"
    ),
    "packages/billing/CLAUDE.md": (
        "# Billing package\n"
        "- Amounts are integer cents; a float never holds money.\n"
        "- Ledger entries are append-only; correct one with a reversing entry.\n"
        "- Every public function states its currency in the name or the signature.\n"
        "- Rounding happens once, at the boundary, with banker's rounding.\n"
    ),
}

# The sequence of files Claude touches in the session of Example 2: (action, path).
SESSION: list[tuple[str, str]] = [
    ("read", "src/cart/Cart.tsx"),
    ("edit", "src/cart/Cart.test.tsx"),
    ("write", "terraform/network/main.tf"),
    ("edit", "packages/api/orders/handler.py"),
    ("edit", "README.md"),
    ("edit", "packages/billing/ledger.py"),
    ("read", "src/cart/Cart.test.tsx"),
]

# Example 3: test files spread across six directories, with a component beside each test.
TEST_DIRS = ["src/cart", "src/checkout", "src/catalog", "src/account", "packages/ui/buttons", "packages/ui/forms"]
TEST_RULE_TEXT = (
    "# Component tests\n"
    "- Query by role or label, never by CSS class.\n"
    "- One behaviour per test; the name says what the user sees.\n"
    "- Mock the network at the boundary with the shared test server.\n"
    "- No snapshot of a whole page; assert the part that matters.\n"
)
TEST_MARKER = "Query by role or label"
BILLING_TEXT = (
    "# Billing package\n"
    "- Amounts are integer cents; a float never holds money.\n"
    "- Ledger entries are append-only; correct one with a reversing entry.\n"
)

# Example 4: a repository whose tests live at several depths, and four rules that are meant to cover them.
REPO_FILES: list[str] = [
    "src/index.tsx", "src/cart/Cart.tsx", "src/cart/Cart.test.tsx", "src/checkout/Checkout.tsx",
    "src/checkout/Checkout.test.tsx", "src/ui/Button.tsx", "src/ui/Button.test.tsx", "packages/api/orders/handler.py",
    "terraform/main.tf", "terraform/modules/net/vpc.tf", "README.md",
]
INTENDED_TESTS = ["src/cart/Cart.test.tsx", "src/checkout/Checkout.test.tsx", "src/ui/Button.test.tsx"]
INTENDED_TF = ["terraform/main.tf", "terraform/modules/net/vpc.tf"]
INTENDED_TSX = ["src/index.tsx", "src/cart/Cart.tsx", "src/checkout/Checkout.tsx", "src/ui/Button.tsx"]

BROKEN_RULES: list[dict] = [
    {"case": "wrong glob: * does not cross directories", "intended": INTENDED_TESTS,
     "text": "---\npaths:\n  - \"src/*.test.tsx\"\n---\n# Tests\n- Query by role.\n"},
    {"case": "misspelled key: path instead of paths", "intended": INTENDED_TESTS,
     "text": "---\npath:\n  - \"**/*.test.tsx\"\n---\n# Tests\n- Query by role.\n"},
    {"case": "wrong base: pattern written from the monorepo parent", "intended": INTENDED_TSX,
     "text": "---\npaths:\n  - \"shop/src/**/*.tsx\"\n---\n# Components\n- One component per file.\n"},
    {"case": "wrong base: leading ./", "intended": INTENDED_TF,
     "text": "---\npaths:\n  - \"./terraform/**/*\"\n---\n# Infrastructure\n- Tag every resource.\n"},
    {"case": "unbalanced brace", "intended": INTENDED_TSX,
     "text": "---\npaths:\n  - \"src/**/*.{ts,tsx\"\n---\n# Components\n- One component per file.\n"},
    {"case": "unparseable frontmatter: an unclosed bracket", "intended": INTENDED_TSX,
     "text": "---\npaths: [\"src/**/*.tsx\"\n---\n# Components\n- One component per file.\n"},
    {"case": "control: a correct rule", "intended": INTENDED_TESTS,
     "text": "---\npaths:\n  - \"**/*.test.tsx\"\n---\n# Tests\n- Query by role.\n"},
]
