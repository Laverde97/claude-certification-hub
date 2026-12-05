"""Decomposition strategies as small deterministic models (no model calls).

  * `prompt_chain` runs a FIXED sequence of steps; each step receives the previous output,
    and an optional gate per step stops the chain with a logged reason when its check fails.
    This is prompt chaining: predictable, repeatable, easy to test.
  * `review_single_pass` vs `review_per_file` + `integration_pass` illustrate attention
    dilution with an explicit, simplified ATTENTION BUDGET: a single pass over many files can
    examine only so many lines in depth. The budget, and modelling it as a cut-off by
    position, are teaching simplifications, not a measurement or a claimed mechanism of any
    model; the structural point is that local issues and cross-file issues need different
    passes. The integration pass receives only the interface listing; per-file findings and
    summaries go to the report.
  * `adaptive_plan` maps structure, ranks high-impact areas and re-plans when a dependency is
    discovered: subtasks are generated from what each step finds.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Callable

DATA = json.loads((Path(__file__).parent / "data" / "codebase.json").read_text(encoding="utf-8"))
FILES = DATA["files"]
ATTENTION_LINES = 1200  # simplified budget of lines one pass can examine in depth (assumption)


# --- Prompt chaining ---------------------------------------------------------------------------
def prompt_chain(steps: list, initial: object) -> list[tuple[str, object]]:
    """Run fixed steps in order; each gets the previous output.

    A step is (name, fn) or (name, fn, gate). `gate(output)` returns None to continue or a
    reason string to stop: the trail then ends with ("gate failed: <name>", reason).
    """
    trail, value = [], initial
    for step in steps:
        name, fn, gate = (*step, None) if len(step) == 2 else step
        value = fn(value)
        trail.append((name, value))
        reason = gate(value) if gate else None
        if reason:
            trail.append((f"gate failed: {name}", reason))
            break
    return trail


# --- Code review ---------------------------------------------------------------------------------
def local_issues(path: str) -> list[dict]:
    return [{"file": path, **i} for i in FILES[path]["issues"]]


def review_single_pass(paths: list[str]) -> list[dict]:
    """One pass over everything: issues beyond the attention budget are missed (simplified)."""
    found, seen_lines = [], 0
    for path in paths:
        for issue in local_issues(path):
            if seen_lines + issue["line"] <= ATTENTION_LINES:
                found.append(issue)
        seen_lines += FILES[path]["lines"]
    return found


def review_per_file(paths: list[str]) -> list[dict]:
    """Local pass per file: each file fits the budget on its own."""
    return [i for p in paths for i in local_issues(p) if i["line"] <= ATTENTION_LINES]


def _name(sig: str) -> str:
    """'tax.rate(region)' -> 'rate'; 'total(items, currency)' -> 'total'."""
    return sig.split("(")[0].split(".")[-1]


def _module(path: str) -> str:
    return path.rsplit("/", 1)[-1].removesuffix(".py")


def interface_listing(paths: list[str]) -> dict[str, dict]:
    """What the integration pass receives: exports and imports with arity, no code, no issues."""
    return {p: {"exports": dict(FILES[p]["exports"]), "imports": dict(FILES[p]["imports"])} for p in paths}


def file_summary(path: str, issues: list[dict]) -> str:
    return f"{path}: {FILES[path]['lines']} lines, {sum(i['file'] == path for i in issues)} local issues"


def integration_pass(interfaces: dict[str, dict]) -> list[dict]:
    """Cross-file pass over the interface listing: calls whose arity differs from the definition."""
    exports = {(_module(p), _name(sig)): arity for p, itf in interfaces.items() for sig, arity in itf["exports"].items()}
    issues = []
    for p, itf in interfaces.items():
        for sig, arity in itf["imports"].items():
            key = (sig.split(".")[0], _name(sig))          # imports are module-qualified: module.name(...)
            if key in exports and exports[key] != arity:
                issues.append({"file": p, "kind": f"calls {key[0]}.{key[1]} with {arity} args; definition takes {exports[key]}"})
    return issues


# --- Adaptive investigation ----------------------------------------------------------------------
def impact(module: dict) -> float:
    """High impact = changes often, breaks often, poorly tested (simple, explainable score)."""
    return round((module["churn"] / 10 + module["incidents"] * 2) * (1 - module["coverage"]), 2)


def ordered_plan(modules: dict) -> list[str]:
    """Rank by impact, then put every dependency before the module that needs it."""
    ranked = sorted(modules, key=lambda m: -impact(modules[m]))
    plan: list[str] = []

    def visit(m: str) -> None:
        for dep in modules[m]["depends_on"]:
            if dep in modules and dep not in plan:
                visit(dep)
        if m not in plan:
            plan.append(m)
    for m in ranked:
        visit(m)
    return plan


def adaptive_plan(legacy: dict, budget: int = 4) -> list[dict]:
    """Map -> rank -> plan; when testing a module reveals an untested dependency, re-plan."""
    modules = {k: dict(v) for k, v in legacy["modules"].items()}
    log = [{"step": "map", "modules": len(modules)},
           {"step": "plan", "order": ordered_plan(modules)[:budget]}]
    done: list[str] = []
    while len(done) < min(budget, len(modules)):
        nxt = next(m for m in ordered_plan(modules) if m not in done)
        found = legacy["discovered_while_testing"].get(nxt, [])
        new = [d for d in found if d not in modules]
        if new:   # discovery changes the plan: test the dependency first
            for d in new:
                modules[d] = dict(legacy["late_modules"][d])
            modules[nxt]["depends_on"] = modules[nxt]["depends_on"] + new
            log.append({"step": "replan", "reason": f"{nxt} depends on untested {', '.join(new)}",
                        "order": [m for m in ordered_plan(modules) if m not in done][:budget - len(done)]})
            continue
        done.append(nxt)
        log.append({"step": "test", "module": nxt})
    return log


def adaptive_review(paths: list[str]) -> list[dict]:
    """An adaptive planner applied to a PREDICTABLE review: it plans first, then runs the steps."""
    log = [{"step": "plan", "generated": [f"analyse {p}" for p in paths] + ["integration pass"]}]
    log += [{"step": "run", "task": t} for t in log[0]["generated"]]
    return log
