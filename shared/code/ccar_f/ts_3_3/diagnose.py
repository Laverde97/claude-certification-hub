"""Diagnose a rule that does not fire (or fires everywhere), with a suggested repair.

TEACHING MODEL of a debugging aid, not a Claude Code feature. It lints the rule file (rules.lint), counts how many files of a
synthetic repository the globs match, and tries a few mechanical rewrites of each pattern to suggest one that reaches the files the
author meant. The rewrites are teaching choices: strip a leading `./`; drop leading segments (a pattern written from a parent
directory); replace a leading path with `**/`; replace `*` with `**` in a directory segment; close an open brace.
"""
from __future__ import annotations

from dataclasses import dataclass

from .globmatch import matches
from .rules import Finding, Rule, applies, lint, parse_rule


def candidates(pattern: str) -> list[tuple[str, str]]:
    """(rewritten pattern, reason) pairs, most conservative first."""
    out: list[tuple[str, str]] = []
    if pattern.startswith("./"):
        out.append((pattern[2:], "drop the leading ./ (patterns are project-relative)"))
    base = pattern[2:] if pattern.startswith("./") else pattern
    segs = base.split("/")
    for i in range(1, len(segs) - 1):
        out.append(("/".join(segs[i:]), f"drop the leading `{'/'.join(segs[:i])}/`: the pattern was written from a parent directory"))
    if pattern.count("{") > pattern.count("}"):
        out.append((pattern + "}" * (pattern.count("{") - pattern.count("}")), "close the brace"))
    parts = pattern.split("/")
    for i, seg in enumerate(parts[:-1]):
        if "*" in seg and seg != "**":
            out.append(("/".join(parts[:i] + ["**"] + parts[i + 1:]), f"use `**` for `{seg}`: a single `*` never crosses a directory"))
    if len(parts) > 1 and parts[-2] != "**":
        out.append(("/".join(parts[:-1] + ["**", parts[-1]]), "add `**/` before the file name: a single `*` never crosses a directory, so nested files were missed"))
    if len(parts) > 1:
        out.append(("**/" + parts[-1], "match the file name at any depth with a leading `**/`"))
    return out


@dataclass
class Diagnosis:
    case: str
    findings: list[Finding]
    matched_repo: int
    matched_intended: int
    intended: int
    loads_at_launch: bool
    suggestion: tuple[str, str] | None


def diagnose(case: str, text: str, repo: list[str], intended: list[str]) -> Diagnosis:
    rule: Rule = parse_rule(".claude/rules/example.md", text)
    findings = lint(rule)
    hits = [p for p in repo if applies(rule, p)]
    got = [p for p in intended if applies(rule, p)]
    suggestion = None
    if rule.paths and len(got) < len(intended):
        for pat in rule.paths:
            for cand, why in candidates(pat):
                if all(matches(cand, p) for p in intended):
                    suggestion = (cand, why)
                    break
            if suggestion:
                break
    return Diagnosis(case, findings, len(hits), len(got), len(intended), rule.paths is None, suggestion)
