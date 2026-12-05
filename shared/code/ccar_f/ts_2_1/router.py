"""A deterministic tool router and a description linter: a teaching model (NOT how Claude selects tools).

Claude chooses a tool by reading every tool's name and description, together with the request
and the system prompt; the exact mechanism is not a keyword counter. This module keeps only
the one property the guide builds on: the description is the main signal for selection, so
when two descriptions say nearly the same thing, nothing separates the tools.

  * `route` scores each tool by the words its name and description share with the request.
    A word that appears in every tool's text is worth little (it does not discriminate); a
    word that appears in one tool's text is worth a lot. If the best two scores are too close,
    the choice is reported as AMBIGUOUS: the model has nothing to decide with.
  * `KeywordRule` models a system-prompt instruction that fires on words. A rule that fires
    adds a large bonus to its tool, which can outweigh a good description.
  * `lint_description` checks a description for the five things the guide asks for; `lint_overlap`
    flags pairs of tools whose descriptions are nearly the same text.

Everything is offline, deterministic and standard-library only. The numbers (the 20 % margin,
the +8.0 bonus, the 0.5 overlap limit) are teaching assumptions.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

STOPWORDS = frozenset(
    "a an the of to in on for and or with from by is are be this that these those it its as at into "
    "can will not no use used using when you your any all each per if then than so do does".split())
MARGIN = 0.20          # teaching assumption: the top score must beat the runner-up by 20 %
BONUS = 8.0            # teaching assumption: strength of a keyword rule from the system prompt
OVERLAP_LIMIT = 0.5    # teaching assumption: Jaccard similarity above which two descriptions overlap


def stem(word: str) -> str:
    """Crude stemmer: enough to make analyse/analyses/analyzed/analyzing collide."""
    w = word.lower().replace("ys", "yz").replace("yse", "yze")
    for suffix in ("ing", "ed", "es", "s", "e"):
        if w.endswith(suffix) and len(w) - len(suffix) >= 4:
            return w[: -len(suffix)]
    return w


def tokens(text: str) -> set[str]:
    return {stem(w) for w in re.findall(r"[a-zA-Z]+", text.replace("_", " ")) if w.lower() not in STOPWORDS}


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    input_schema: dict = field(default_factory=lambda: {"type": "object", "properties": {}})

    def text_tokens(self) -> set[str]:
        return tokens(self.name) | tokens(self.description)

    def definition(self) -> dict:
        """The shape sent to the API: name, description and input_schema (see the tool-use docs)."""
        return {"name": self.name, "description": self.description, "input_schema": self.input_schema}


@dataclass(frozen=True)
class KeywordRule:
    """A system-prompt instruction that fires when any trigger phrase appears in the request."""
    triggers: tuple[str, ...]
    tool: str
    text: str = ""

    def fires(self, query: str) -> bool:
        q = query.lower()
        return any(t in q for t in self.triggers)


@dataclass
class Routing:
    chosen: str
    scores: dict[str, float]
    ambiguous: bool
    fired: list[str]

    def outcome(self, expected: str) -> str:
        if self.ambiguous:
            return "ambiguous"
        return "correct" if self.chosen == expected else "WRONG"


def route(query: str, tools: list[Tool], rules: tuple[KeywordRule, ...] = ()) -> Routing:
    q = tokens(query)
    holders = {t.name: t.text_tokens() for t in tools}
    scores: dict[str, float] = {}
    for t in tools:
        # a word found in many tools' text separates nothing: weight it by how rare it is
        scores[t.name] = round(sum(1.0 / sum(w in h for h in holders.values()) for w in q & holders[t.name]), 2)
    fired = []
    for rule in rules:
        if rule.fires(query) and rule.tool in scores:
            scores[rule.tool] = round(scores[rule.tool] + BONUS, 2)
            fired.append(rule.tool)
    ranked = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
    top, second = ranked[0][1], ranked[1][1] if len(ranked) > 1 else 0.0
    ambiguous = top == 0 or (top - second) < MARGIN * top
    return Routing(ranked[0][0], scores, ambiguous, fired)


def evaluate(tools: list[Tool], cases: list[tuple[str, str]], rules: tuple[KeywordRule, ...] = ()) -> dict:
    """cases: (query, expected tool name). Returns counts and per-case results."""
    results = []
    for query, expected in cases:
        r = route(query, tools, rules)
        results.append((query, expected, r))
    counts = {"correct": 0, "WRONG": 0, "ambiguous": 0}
    for _, expected, r in results:
        counts[r.outcome(expected)] += 1
    return {"counts": counts, "results": results}


# ---------------------------------------------------------------- description linter
CHECKS = {
    "purpose": "states what the tool does in a sentence of its own",
    "inputs": "says what input it takes and in what format",
    "example": "gives an example request or input",
    "edge_cases": "says what happens in edge cases (empty, missing, unsupported, failure)",
    "boundary": "says when to use it instead of a similar tool, or when not to use it",
}
_PATTERNS = {
    "inputs": r"\b(input|accepts?|takes?|expects?|requires?|parameter|format|url|json|string|id)\b",
    "example": r"\b(example|e\.g\.|for instance|such as)\b",
    "edge_cases": r"\b(edge|empty|missing|unsupported|fails?|error|not found|invalid|unknown|refused|if (?:several|no|it|there|a|an)\b|returns? (?:an? )?(?:error|empty|null)|if the)\b",
    "boundary": r"\b(instead of|rather than|do not use|don't use|not for|use .{0,40} (?:when|for)|unlike|only for|only when|not to)\b",
}


def sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]


def lint_description(tool: Tool) -> dict:
    """Return {'passed': [...], 'missing': [...], 'sentences': n}. A checklist, not a quality score."""
    d = tool.description
    found = {"purpose": len(sentences(d)) >= 1 and len(tokens(d)) >= 3}
    for key, pattern in _PATTERNS.items():
        found[key] = re.search(pattern, d, re.I) is not None
    return {"passed": [k for k in CHECKS if found[k]], "missing": [k for k in CHECKS if not found[k]],
            "sentences": len(sentences(d))}


def jaccard(a: set[str], b: set[str]) -> float:
    return len(a & b) / len(a | b) if a | b else 0.0


def lint_overlap(tools: list[Tool]) -> list[tuple[str, str, float]]:
    """Pairs of tools whose names+descriptions share most of their words."""
    out = []
    for i, a in enumerate(tools):
        for b in tools[i + 1:]:
            sim = round(jaccard(a.text_tokens(), b.text_tokens()), 2)
            if sim >= OVERLAP_LIMIT:
                out.append((a.name, b.name, sim))
    return out


def check_contract(tool: Tool, args: dict) -> list[str]:
    """Check arguments against a (small subset of) JSON Schema: required, type, enum."""
    schema, errors = tool.input_schema, []
    props = schema.get("properties", {})
    for name in schema.get("required", []):
        if name not in args:
            errors.append(f"missing required field {name!r}")
    kinds = {"string": str, "integer": int, "array": list, "boolean": bool}
    for name, value in args.items():
        if name not in props:
            errors.append(f"unknown field {name!r}")
            continue
        spec = props[name]
        if not isinstance(value, kinds.get(spec.get("type"), object)):
            errors.append(f"{name!r} should be {spec.get('type')}")
        elif "enum" in spec and value not in spec["enum"]:
            errors.append(f"{name!r} must be one of {spec['enum']}")
    return errors


def audit_rule(rule: KeywordRule, cases: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """Review a system-prompt rule against realistic requests: return (request, expected) pairs where the
    rule fires although the request belongs to another tool (an unintended association)."""
    return [(q, expected) for q, expected in cases if rule.fires(q) and expected != rule.tool]
