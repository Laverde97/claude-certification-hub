"""Synthetic configuration files and server catalogues. Nothing here is read from a real home directory.

The two dicts mimic the shape of a project `.mcp.json` and of the `mcpServers` entry of a user-level
configuration file. Every secret is a `${VAR}` placeholder; the fake environment holds obviously fake values.
"""
from __future__ import annotations

PROJECT_MCP_JSON = {
    "mcpServers": {
        "issues": {
            "type": "http",
            "url": "https://issues.example.org/mcp",
            "headers": {"Authorization": "Bearer ${ISSUES_TOKEN}"},
        },
        "docs": {
            "command": "docs-server",
            "args": ["--root", "${DOCS_ROOT:-./docs}"],
            "env": {"DOCS_API_KEY": "${DOCS_API_KEY}"},
        },
        "deploys": {
            "command": "deploy-status-server",
            "args": [],
            "env": {"DEPLOY_REGION": "${DEPLOY_REGION:-eu-west}"},
        },
    }
}

USER_CONFIG = {
    "mcpServers": {
        "scratch-db": {"command": "sqlite-server", "args": ["--db", "${SCRATCH_DB:-./scratch.db}"]},
        "issues": {  # same name as a project server: a personal variant
            "type": "http",
            "url": "https://issues-sandbox.example.org/mcp",
            "headers": {"Authorization": "Bearer ${SANDBOX_TOKEN}"},
        },
    }
}

# A project file as a careless author might commit it: literal credentials.
LEAKY_PROJECT_MCP_JSON = {
    "mcpServers": {
        "issues": {
            "type": "http",
            "url": "https://issues.example.org/mcp",
            "headers": {"Authorization": "Bearer literal-token-not-real"},
        },
        "docs": {"command": "docs-server", "args": ["--api-key=literal-key-not-real"],
                 "env": {"DOCS_API_KEY": "literal-key-not-real", "DOCS_ROOT": "./docs"}},
        "reports": {"type": "http", "url": "https://svc:***@reports.example.org/mcp"},
        "deploys": {"command": "deploy-status-server", "env": {"DEPLOY_REGION": "${DEPLOY_REGION:-eu-west}"}},
    }
}

# A fake process environment. DOCS_ROOT, DEPLOY_REGION and SCRATCH_DB are deliberately unset (defaults apply);
# SANDBOX_TOKEN and DOCS_API_KEY are unset, so a server that needs them cannot be configured.
FAKE_ENV = {"ISSUES_TOKEN": "test-token-not-real"}

ISSUES = [
    ("ISS-101", "Checkout fails when the cart has a gift card", "open", "billing"),
    ("ISS-102", "Typo in the onboarding email", "closed", "content"),
    ("ISS-103", "Checkout page slow on mobile", "open", "frontend"),
    ("ISS-104", "Add dark mode to the dashboard", "open", "frontend"),
    ("ISS-105", "Checkout total rounds incorrectly", "closed", "billing"),
    ("ISS-106", "Export to CSV drops the last row", "open", "reports"),
    ("ISS-107", "Rate limit message is unclear", "open", "api"),
    ("ISS-108", "Checkout retries create duplicate orders", "open", "billing"),
    ("ISS-109", "Update the privacy notice", "closed", "content"),
    ("ISS-110", "Search ignores accents", "open", "search"),
    ("ISS-111", "Webhook signature check fails on empty body", "open", "api"),
    ("ISS-112", "Improve the empty-state illustration", "closed", "frontend"),
]
OWNERS = {"billing": "payments-team", "frontend": "web-team", "content": "docs-team",
          "reports": "data-team", "api": "platform-team", "search": "search-team"}

# What each server offers once connected: tool names with descriptions, and whether it exposes resources.
SERVER_TOOLS = {
    "issues": [("search_issues", "Search issues"), ("get_issue", "Fetch one issue by id"), ("list_issue_ids", "List all issue ids")],
    "docs": [("find_page", "Find a documentation page by title")],
    "deploys": [("deploy_status", "Show the status of the latest deploy")],
    "scratch-db": [("query", "Run a read-only query on the scratch database")],
}
