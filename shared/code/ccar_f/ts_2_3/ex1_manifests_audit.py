"""Example 1 — role manifests versus one manifest with everything, and an audit of each.

Run: python3 -m ccar_f.ts_2_3.ex1_manifests_audit
"""
from __future__ import annotations

import sys

from .catalog import ALL_TOOLS, BY_NAME, ROLE_MANIFESTS, audit


def main(argv: list[str]) -> None:
    print("== scoped manifests (one per role)")
    for role, manifest in ROLE_MANIFESTS.items():
        findings = audit(role, manifest)
        print(f"  {role:16} {len(manifest)} tools: {', '.join(manifest)}")
        print(f"  {'':16} audit: {'; '.join(findings) if findings else 'no findings'}")
    print("== the same agent with every tool")
    findings = audit("synthesis_agent", ALL_TOOLS)
    print(f"  synthesis_agent  {len(ALL_TOOLS)} tools; {len(findings)} findings")
    for f in findings:
        print(f"    - {f}")
    print("== a tempting 'scoped' manifest with two mistakes")
    manifest = ("merge_findings", "write_report", "fetch_url", "verify_fact", "load_document")
    for f in audit("synthesis_agent", manifest):
        print(f"    - {f}")
    print(f"  generic tools in the catalogue: {', '.join(t.name for t in BY_NAME.values() if t.generic)}")


if __name__ == "__main__":
    main(sys.argv[1:])
