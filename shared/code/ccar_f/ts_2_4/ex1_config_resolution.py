"""Example 1 — project and user scopes, ${VAR} expansion, name clashes and approval.

Run: python3 -m ccar_f.ts_2_4.ex1_config_resolution
"""
from __future__ import annotations

import sys

from . import config
from .fixtures import FAKE_ENV, PROJECT_MCP_JSON, USER_CONFIG


def main(argv: list[str]) -> None:
    print("== expansion of single values (env has only ISSUES_TOKEN)")
    for text in ("Bearer ${ISSUES_TOKEN}", "${DOCS_ROOT:-./docs}", "${DOCS_API_KEY}", "plain text"):
        print(f"  {text!r:28} -> {config.expand(text, FAKE_ENV)}")
    print("== project + user, resolved")
    resolved = config.resolve(PROJECT_MCP_JSON, USER_CONFIG, FAKE_ENV)
    for name, server in resolved["servers"].items():
        print(f"  {name:11} scope={server['scope']:8} shadowed={server['shadowed']} config={server['config']}")
    print(f"  unavailable (variable unset, no default): {resolved['unavailable']}")
    print("== with a fuller environment")
    full = {**FAKE_ENV, "DOCS_API_KEY": "test-key-not-real"}
    resolved = config.resolve(PROJECT_MCP_JSON, USER_CONFIG, full)
    print(f"  servers={sorted(resolved['servers'])} unavailable={resolved['unavailable']}")
    print("== approval of project-scoped servers")
    for scope in ("project", "user"):
        for interactive in (True, False):
            print(f"  scope={scope:8} interactive={interactive!s:5} asks first: {config.needs_approval(scope, interactive)}")


if __name__ == "__main__":
    main(sys.argv[1:])
