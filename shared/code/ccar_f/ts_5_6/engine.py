"""A teaching model of provenance in multi-source synthesis. Deterministic, offline, standard library only.

What is simulated, and what is not
- No model reads anything. The claims come from world.py; "summarising" and "synthesising" are plain functions.
- The excerpt check is a text-contains test on a number. It cannot tell whether the passage means what the claim says.
- None of this is a feature of the Claude API. The API's citations feature (document and search-result locations) is
  described on the pages; the claim records, the merge and the classification below are a design you build yourself.
"""
from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass
from typing import Callable

from .world import Claim, TOPIC_LABEL

TOLERANCE = 0.05     # two values within 5 % of each other count as the same figure (invented policy)


# --- records ---------------------------------------------------------------------------------------------------------

def fmt(c: Claim) -> str:
    if c.value is None:
        return "-"
    if c.unit == "%":
        return f"{c.value:.1f} %"
    if c.unit == "USD":
        return f"USD {c.value:,.0f}"
    if c.unit.startswith("USD/"):
        return f"USD {c.value:.2f}/{c.unit[4:]}"
    return f"{c.value:g} {c.unit}".strip()


def cite(c: Claim) -> str:
    """The short human form of a mapping: document and publication date."""
    return f"{c.document}, published {c.published or 'no date'}"


def _norm(s: str) -> str:
    return " ".join(s.replace(",", "").split()).lower()


def excerpt_supports(c: Claim) -> bool:
    """True when the claim's number appears in its excerpt (commas ignored). A text test, not a reading."""
    if c.value is None:
        return bool(c.excerpt.strip())
    return re.search(rf"(?<![\d.]){re.escape(f'{c.value:g}')}(?!\d)", _norm(c.excerpt)) is not None


def problems(c: Claim) -> list[str]:
    """What stops a claim from being used downstream. Nothing here judges whether the claim is true."""
    out = []
    if not c.url:
        out.append("no URL")
    if not c.document:
        out.append("no document name")
    if not c.excerpt.strip():
        out.append("no excerpt")
    elif not excerpt_supports(c):
        out.append("excerpt does not contain the value")
    if not c.period:
        out.append("no period (what time the figure describes)")
    if not c.published:
        out.append("no publication date")
    return out


def blocking(c: Claim) -> list[str]:
    """The problems that make a claim unusable. A missing date is not one: the claim is kept and placed under 'cannot be placed in time'."""
    return [p for p in problems(c) if not p.startswith(("no period", "no publication"))]


def merge(outputs: dict[str, list[Claim]]) -> list[Claim]:
    """Combine subagent outputs. Claims about the same document, topic, period and value become one, with every finder recorded."""
    merged: dict[tuple, Claim] = {}
    for agent in sorted(outputs):
        for c in outputs[agent]:
            key = (c.url, c.topic, c.period, c.value)
            if key in merged:
                old = merged[key]
                best = old if len(old.excerpt) >= len(c.excerpt) else c
                merged[key] = Claim(**{**best.__dict__, "found_by": tuple(sorted(set(old.found_by) | set(c.found_by)))})
            else:
                merged[key] = c
    return sorted(merged.values(), key=lambda c: c.cid)


def merge_last_wins(outputs: dict[str, list[Claim]]) -> list[Claim]:
    """The anti-pattern: one entry per topic, the last one written. Everything else, and its source, is gone."""
    latest: dict[str, Claim] = {}
    for agent in sorted(outputs):
        for c in outputs[agent]:
            latest[c.topic] = c
    return sorted(latest.values(), key=lambda c: c.cid)


# --- compression that drops attribution -------------------------------------------------------------------------------

@dataclass(frozen=True)
class Statement:
    """A sentence of a summary, with the claims behind it (empty when attribution was dropped)."""
    topic: str
    text: str
    support: tuple[Claim, ...] = ()


def compress(claims: list[Claim], keep_mappings: bool) -> list[Statement]:
    """Turn claims into summary sentences, one per claim. Without mappings only the bare sentence survives."""
    out = []
    for c in sorted(claims, key=lambda c: c.cid):
        out.append(Statement(c.topic, f"{TOPIC_LABEL[c.topic]}: {fmt(c)}.", (c,) if keep_mappings else ()))
    return out


def recompress(statements: list[Statement]) -> list[Statement]:
    """A second summarising layer (a coordinator condensing subagent summaries): one sentence per topic. Mappings are merged, not dropped."""
    by_topic: dict[str, list[Statement]] = defaultdict(list)
    for s in statements:
        by_topic[s.topic].append(s)
    out = []
    for topic, items in sorted(by_topic.items()):
        values = list(dict.fromkeys(s.text.split(": ", 1)[1].rstrip(".") for s in items))
        body = values[0] if len(values) == 1 else f"{values[0]} to {values[-1]}"
        out.append(Statement(topic, f"{TOPIC_LABEL[topic]}: {body}.", tuple(c for s in items for c in s.support)))
    return out


def answer_challenge(statements: list[Statement], topic: str) -> list[Claim]:
    """A reviewer asks where a statement comes from. The only possible answer is the claims attached to it."""
    return [c for s in statements if s.topic == topic for c in s.support]


# --- classification: agreement, conflict, time ------------------------------------------------------------------------

@dataclass(frozen=True)
class Finding:
    topic: str
    period: str | None
    status: str                      # agreed | single | conflict | recheck | undated
    claims: tuple[Claim, ...]


def close(a: float, b: float, tol: float = TOLERANCE) -> bool:
    return abs(a - b) <= tol * max(abs(a), abs(b))


def classify(claims: list[Claim], tol: float = TOLERANCE) -> list[Finding]:
    """One finding per topic and period. Documents, not claims, are what agree or disagree."""
    groups: dict[tuple[str, str | None], list[Claim]] = defaultdict(list)
    for c in claims:
        groups[(c.topic, c.period)].append(c)
    out = []
    for (topic, period), cs in sorted(groups.items(), key=lambda kv: (kv[0][0], kv[0][1] or "")):
        cs = sorted(cs, key=lambda c: c.cid)
        numeric = [c for c in cs if c.value is not None]
        same_doc_differs = any(a.url == b.url and not close(a.value, b.value, tol) for a in numeric for b in numeric)
        if period is None:
            status = "undated"
        elif same_doc_differs:
            status = "recheck"       # one document, two values: an extraction problem, not a disagreement between sources
        elif len({c.url for c in cs}) == 1:
            status = "single"
        elif all(close(a.value, b.value, tol) for a in numeric for b in numeric):
            status = "agreed"
        else:
            status = "conflict"
        out.append(Finding(topic, period, status, tuple(cs)))
    return out


def disagreeing_pairs(claims: list[Claim], date_aware: bool, tol: float = TOLERANCE) -> list[tuple[Claim, Claim]]:
    """Pairs of different documents whose values differ by more than the tolerance. Date-blind pairs ignore the period."""
    pairs = []
    cs = sorted((c for c in claims if c.value is not None), key=lambda c: c.cid)
    for i, a in enumerate(cs):
        for b in cs[i + 1:]:
            if a.topic != b.topic or a.url == b.url or close(a.value, b.value, tol):
                continue
            if date_aware and a.period != b.period:
                continue
            pairs.append((a, b))
    return pairs


def series(claims: list[Claim], topic: str) -> list[Claim]:
    """The claims of one topic ordered by the period they describe (then by publication date)."""
    return sorted((c for c in claims if c.topic == topic and c.period), key=lambda c: (c.period, c.published or ""))


def like_for_like(a: Claim, b: Claim) -> bool:
    """A change between two periods means something only when the number was produced the same way."""
    return a.method == b.method


# --- resolving a conflict ---------------------------------------------------------------------------------------------

RULES: dict[str, Callable[[list[Claim]], float]] = {
    "first listed": lambda cs: cs[0].value,
    "highest": lambda cs: max(c.value for c in cs),
    "average": lambda cs: sum(c.value for c in cs) / len(cs),
    "newest published": lambda cs: max(cs, key=lambda c: c.published or "").value,
}


def resolve_arbitrary(f: Finding, rule: str) -> float:
    """Pick one number with a rule and say nothing else. Every rule returns an answer, which is the problem."""
    return RULES[rule](list(f.claims))


def annotate(f: Finding, labels: dict[str, str] = TOPIC_LABEL) -> list[str]:
    """Every value with its document, publication date and method."""
    lines = [f"{labels[f.topic]}, {f.period}: documents differ"]
    lines += [f"    {fmt(c):<8} {c.document} (published {c.published}); method: {c.method}" for c in f.claims]
    return lines


@dataclass(frozen=True)
class Decision:
    finding: Finding
    chosen: str                      # claim id the coordinator prefers for the question asked
    basis: str                       # why: the definition the question uses, in words

    @property
    def alternatives(self) -> list[Claim]:
        return [c for c in self.finding.claims if c.cid != self.chosen]


def decide(f: Finding, chosen: str, basis: str) -> Decision:
    """The coordinator's choice. It needs a claim of the finding and a stated reason; the other values stay in the record."""
    if f.status != "conflict":
        raise ValueError("only a conflict needs a decision")
    if chosen not in {c.cid for c in f.claims}:
        raise ValueError("the chosen claim is not part of this finding")
    if not basis.strip():
        raise ValueError("a decision without a stated basis is an arbitrary pick")
    return Decision(f, chosen, basis)


# --- the report -------------------------------------------------------------------------------------------------------

SECTIONS = [("agreed", "Well established (two or more documents agree)"),
            ("conflict", "Contested (credible documents differ)"),
            ("single", "One source only"),
            ("recheck", "Needs a recheck (one document, two values)"),
            ("undated", "Cannot be placed in time (no period)")]


def render_report(findings: list[Finding], labels: dict[str, str] = TOPIC_LABEL, decisions: dict[tuple[str, str], Decision] | None = None) -> list[str]:
    """Sections by status; each line carries its mappings. Financial findings go to a table, news to a sentence,
    technical findings to a list item, other figures to one line. Contested findings list every value."""
    decisions = decisions or {}
    out: list[str] = []
    for status, title in SECTIONS:
        items = [f for f in findings if f.status == status]
        if not items:
            continue
        out.append(f"## {title}")
        table = [f for f in items if f.claims[0].kind == "financial" and status != "conflict"]
        if table:
            out.append("   item                           period  value        source (published)")
            for f in table:
                c = f.claims[0]
                out.append(f"   {labels[f.topic]:<30} {f.period:<7} {fmt(c):<12} {c.document} ({c.published})")
        for f in items:
            if f in table:
                continue
            c = f.claims[0]
            if status == "conflict":
                out += annotate(f, labels)
                d = decisions.get((f.topic, f.period or ""))
                if d:
                    ch = next(x for x in f.claims if x.cid == d.chosen)
                    out.append(f"    coordinator's reading for this question: {fmt(ch)}; basis: {d.basis}")
            elif c.kind == "news":
                out.append(f"{c.document} ({c.published}) reports: {c.excerpt}")
            elif c.kind == "technical":
                srcs = "; ".join(dict.fromkeys(f"{x.document}, {x.published}" for x in f.claims))
                out.append(f"  * {labels[f.topic]}: {fmt(c)} [{srcs}; method: {c.method}]")
            elif status == "recheck":
                out.append(f"- {labels[f.topic]}, {f.period}: " + "; ".join(f"{fmt(x)} [{x.document}]" for x in f.claims) + " (go back to the subagent)")
            elif status == "undated":
                out.append(f"- {labels[f.topic]}: {fmt(c)} [{c.document}; no period, no publication date]")
            else:
                srcs = "; ".join(dict.fromkeys(f"{x.document}, {x.published}" for x in f.claims))
                out.append(f"- {labels[f.topic]}, {f.period}: {fmt(c)} [{srcs}]")
    return out


def findings_naming_sources(lines: list[str], findings: list[Finding]) -> tuple[int, int]:
    """(findings whose every document is named somewhere in the report, findings). A check that the renderer drops nothing."""
    text = "\n".join(lines)
    ok = sum(all(c.document in text for c in f.claims) for f in findings)
    return ok, len(findings)
