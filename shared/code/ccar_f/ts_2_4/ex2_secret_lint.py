"""Example 2 — a lint that keeps literal secrets out of a committed .mcp.json.

Run: python3 -m ccar_f.ts_2_4.ex2_secret_lint
"""
from __future__ import annotations

import sys

from . import config
from .fixtures import LEAKY_PROJECT_MCP_JSON, PROJECT_MCP_JSON


def main(argv: list[str]) -> None:
    print("== the leaky project file")
    for finding in config.lint_secrets(LEAKY_PROJECT_MCP_JSON):
        print(f"  FINDING {finding}")
    print("== the corrected project file (placeholders only)")
    findings = config.lint_secrets(PROJECT_MCP_JSON)
    print(f"  findings={findings}")
    print("== the literal values are not echoed by the lint")
    joined = " ".join(config.lint_secrets(LEAKY_PROJECT_MCP_JSON))
    print(f"  any literal value in the report: {'literal-' in joined}")


if __name__ == "__main__":
    main(sys.argv[1:])
