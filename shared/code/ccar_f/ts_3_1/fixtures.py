"""Synthetic file trees. Nothing is read from disk; every file is a plain string.

Paths are relative to a made-up project root ("" is the root). The user's home directory is written `~/` and a
managed-policy file `<managed>/CLAUDE.md`; both are labels of the model, not real locations.
"""
from __future__ import annotations

# ---- the shared repository: what a clone contains (CLAUDE.local.md is kept in .gitignore, so it is never here) ----------
TRACKED: dict[str, str] = {
    "README.md": "# Shop\nA small shop: a backend API and a web client.\n",
    "CLAUDE.md": (
        "# Shop repository\n"
        "\n"
        "## Commands\n"
        "- Run tests: make test\n"
        "- Lint: make lint\n"
        "\n"
        "## Team rules\n"
        "- Always squash fixup commits before opening a pull request.\n"
        "- See @README.md for the architecture overview.\n"
    ),
    ".claude/rules/security.md": (
        "# Security\n"
        "- Never log customer card data.\n"
        "- Read secrets from the environment; never write them in a file.\n"
    ),
    ".claude/rules/api-docs.md": (
        "---\n"
        "paths:\n"
        "  - \"packages/api/**/*.py\"\n"
        "---\n"
        "# API docs\n"
        "- Every public endpoint has a docstring with its error codes.\n"
    ),
    "docs/standards/api-style.md": "# API style\n- Endpoints return JSON with a stable error object.\n- New endpoints must include a contract test.\n",
    "docs/standards/errors.md": "# Errors\n- Map every domain error to one HTTP status.\n",
    "docs/standards/web-a11y.md": "# Web accessibility\n- Every interactive element is reachable by keyboard.\n",
    "packages/api/CLAUDE.md": (
        "# API package\n"
        "Python service. Standards for this package:\n"
        "@../../docs/standards/api-style.md\n"
        "@../../docs/standards/errors.md\n"
    ),
    "packages/web/CLAUDE.md": (
        "# Web package\n"
        "React client. Standards for this package:\n"
        "@../../docs/standards/web-a11y.md\n"
    ),
    "packages/api/src/orders.py": "def create_order():\n    pass\n",
    "packages/web/src/App.tsx": "export const App = () => null;\n",
}

# ---- what each person adds on their own machine ----------------------------------------------------------------
ALICE_USER = "# My preferences\n- Prefer short answers.\n- Run the formatter before committing.\n"
BOB_USER = "# My preferences\n- Never squash fixup commits before opening a pull request.\n- Explain each step before running it.\n"
ALICE_LOCAL = "# Local notes\n- The sandbox API listens on port 8081.\n"
MANAGED = "# Organisation policy\n- Never commit credentials.\n"

# ---- the same project before and after the rule "moved" to the wrong place ------------------------------------
RULE_SNIPPET = "contract test"
ALICE_USER_WITH_RULE = ALICE_USER + "- New endpoints must include a contract test.\n"

# ---- an import laboratory: chains, code spans, code blocks, external and missing targets ------------------------
IMPORT_LAB: dict[str, str] = {
    "CLAUDE.md": (
        "# Lab\n"
        "Use @docs/one.md for the first topic.\n"
        "Inline code is not an import: `@docs/ignored-span.md` stays as text.\n"
        "```\n"
        "@docs/ignored-block.md\n"
        "```\n"
        "Write to the team at support@example.org for help.\n"
        "Missing target: @docs/not-there.md\n"
        "Shared notes outside the project: @../shared/notes.md\n"
    ),
    "docs/one.md": "# One\n" "@two.md\n",
    "docs/two.md": "# Two\n" "@three.md\n",
    "docs/three.md": "# Three\n" "@four.md\n",
    "docs/four.md": "# Four\n" "@five.md\n",
    "docs/five.md": "# Five: this is the fifth hop and is never loaded\n",
    "docs/ignored-span.md": "# Never loaded\n",
    "docs/ignored-block.md": "# Never loaded\n",
    "../shared/notes.md": "# Shared notes\n- Prefer metric units.\n",
}
IMPORT_LAB_LOOP: dict[str, str] = {
    "CLAUDE.md": "# Loop\n" "@a.md\n",
    "a.md": "# A\n" "@b.md\n",
    "b.md": "# B\n" "@a.md\n",
}


# ---- a monolithic CLAUDE.md, built from topic tables so that it is long enough to need splitting ---------------
def _bullets(rules: list[str]) -> str:
    return "".join(f"- {r}\n" for r in rules)


_TESTING = [f"{kind} tests {rule}." for kind in ("Unit", "Integration", "Contract", "End-to-end", "Snapshot", "Load", "Smoke", "Regression")
            for rule in ("live next to the code they cover", "run without network access", "use fixed clocks and seeds",
                         "name the behaviour, not the function", "clean up what they create", "fail with a readable message",
                         "report their duration", "avoid sharing state with other tests")]
_API = [f"{res} endpoints {rule}." for res in ("Order", "Customer", "Invoice", "Refund", "Catalogue", "Shipping", "Coupon", "Review", "Wishlist")
        for rule in ("return the stable error object", "paginate with a cursor", "validate input before any write",
                     "document every status code", "are idempotent where the verb allows it", "log a request id",
                     "version their payloads")]
_DEPLOY = [f"{env} deployments {rule}." for env in ("Staging", "Canary", "Production", "Demo", "Preview")
           for rule in ("need a green pipeline", "record the version in the changelog", "run the smoke tests afterwards",
                        "keep the previous release for rollback", "are announced in the release channel",
                        "never run on a Friday afternoon", "use the shared runbook", "are verified by a second person")]
_STYLE = [f"{lang} code {rule}." for lang in ("Python", "TypeScript", "SQL", "Shell", "YAML")
          for rule in ("follows the formatter without exceptions", "avoids abbreviations in public names",
                       "keeps functions short enough to read at once", "prefers explicit imports", "comments the why, not the what",
                       "names constants in one place")]

MONOLITH = (
    "# Shop repository\n\n"
    "Shop is a backend API and a web client.\n\n"
    "## Project overview\n" + _bullets(["Backend: Python service in packages/api.", "Client: React app in packages/web.",
                                       "The pipeline runs on every pull request."]) + "\n"
    "## Commands\n" + _bullets(["Run tests: make test", "Lint: make lint", "Build: make build"]) + "\n"
    "## Testing\n" + _bullets(_TESTING) + "\n"
    "## API conventions\n" + _bullets(_API) + "\n"
    "## Deployment\n" + _bullets(_DEPLOY) + "\n"
    "## Code style\n" + _bullets(_STYLE) + "\n"
    "## My editor setup\n" + _bullets(["I use a dark theme.", "Open files in a vertical split.", "Show line numbers."]) + "\n"
    "## Credentials\n" + _bullets(['DEPLOY_TOKEN = "demo-not-a-real-token-0001"', "Rotate the token every quarter."])
)
