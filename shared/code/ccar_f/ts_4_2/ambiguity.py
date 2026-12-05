"""Tool selection for ambiguous requests: instructions alone, examples read literally, examples read for their reasoning.

TEACHING MODEL. The three tools, the four request features and the rule that each feature points at one tool are
teaching choices. Several features can be present in one request, so several tools are plausible; what the examples
add is WHICH CUE WINS over which, and why. Three readers are compared:
  default   no examples: the first plausible tool in the tool list order.
  literal   examples read as a lookup table: a request that closely matches an example's wording gets that example's
            tool; anything else falls back to the default.
  general   examples read for their reasoning: each example says which cue beat which, the mock keeps those
            precedence edges (and their transitive closure) and applies them to features of a new request. If the
            surviving cues point to more than one tool, or to none, it asks a clarifying question instead of guessing.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

TOOLS = ("lookup_customer", "lookup_order", "check_policy")   # list order is the default priority
FEATURE_TOOL = {"account_ref": "lookup_customer", "order_ref": "lookup_order", "status_word": "lookup_order", "policy_word": "check_policy"}
ASK = "ask"


def features(request: str) -> frozenset[str]:
    low = request.lower()
    found = set()
    if re.search(r"\bord-\d+\b", low):
        found.add("order_ref")
    if re.search(r"\bacc-\d+\b|\bmy account\b", low):
        found.add("account_ref")
    if re.search(r"\b(where|status|tracking|arrived|shipped|delivered)\b", low):
        found.add("status_word")
    if re.search(r"\b(return|refund|allowed|eligible|warranty|exchange)\b", low):
        found.add("policy_word")
    return frozenset(found)


@dataclass(frozen=True)
class Example:
    request: str
    chosen: str      # the cue that decided
    beaten: str      # the plausible alternative that lost
    reason: str

    @property
    def tool(self) -> str:
        return FEATURE_TOOL[self.chosen]


EXAMPLES = (
    Example("Where is ORD-1021? I wrote from my account.", "order_ref", "account_ref",
            "An order reference points at one record; the account lookup returns every order of the customer."),
    Example("Can I return the blender from ORD-2210 after 40 days?", "policy_word", "order_ref",
            "The question is about a rule, not about what the order contains; the order can be read after the rule allows a return."),
    Example("Is my warranty valid for the kettle on ACC-1500?", "policy_word", "account_ref",
            "A warranty question is answered by the policy first; the account only matters if the policy says it does."),
    Example("The bag was never delivered and all I have is ACC-64.", "account_ref", "status_word",
            "Without an order reference the order lookup has no key; find the customer first."),
)

# (request, correct action, what makes it hard). The ground truth is a teaching choice.
REQUESTS = (
    ("Where is ORD-3188? I wrote from my account.", "lookup_order", "near copy of example 1"),
    ("Can I return the kettle from ORD-4012 after 40 days?", "check_policy", "near copy of example 2"),
    ("ORD-5120 arrived damaged, am I eligible for a refund?", "check_policy", "new wording, order + policy"),
    ("Has ORD-6001 shipped yet? Logged in as ACC-77.", "lookup_order", "new wording, order + account + status"),
    ("Does the warranty cover ORD-7310 and everything on ACC-12?", "check_policy", "three cues at once"),
    ("Where is my parcel? It was bought on ACC-90.", "lookup_customer", "status question with only an account reference"),
    ("Is ACC-300 covered by the warranty?", "check_policy", "policy + account"),
    ("Where is ORD-8800?", "lookup_order", "one cue only"),
    ("I need help with my order.", ASK, "no cue at all"),
    ("Tracking for ORD-9100, and what is the refund rule?", "check_policy", "status + order + policy"),
)


def _tokens(text: str) -> frozenset[str]:
    return frozenset(re.findall(r"[a-z0-9-]+", text.lower()))


def jaccard(a: str, b: str) -> float:
    ta, tb = _tokens(a), _tokens(b)
    return len(ta & tb) / len(ta | tb)


def decide_default(request: str) -> str:
    tools = {FEATURE_TOOL[f] for f in features(request)}
    return next((t for t in TOOLS if t in tools), ASK)


def decide_literal(request: str, examples: tuple[Example, ...], threshold: float = 0.5) -> str:
    best = max(examples, key=lambda e: jaccard(request, e.request), default=None)
    if best is not None and jaccard(request, best.request) >= threshold:
        return best.tool
    return decide_default(request)


def precedence(examples: tuple[Example, ...]) -> set[tuple[str, str]]:
    edges = {(e.chosen, e.beaten) for e in examples}
    changed = True
    while changed:
        changed = False
        for a, b in list(edges):
            for c, d in list(edges):
                if b == c and (a, d) not in edges:
                    edges.add((a, d))
                    changed = True
    return edges


def decide_general(request: str, examples: tuple[Example, ...]) -> str:
    present = features(request)
    if not present:
        return ASK
    edges = precedence(examples)
    survivors = {f for f in present if not any((g, f) in edges for g in present)}
    tools = {FEATURE_TOOL[f] for f in survivors}
    return next(iter(tools)) if len(tools) == 1 else ASK


READERS = {"default": lambda r, ex: decide_default(r), "literal": decide_literal, "general": decide_general}


def evaluate(reader: str, examples: tuple[Example, ...] = ()) -> dict[str, int]:
    out = {"correct": 0, "wrong": 0, "asked": 0}
    for request, truth, _ in REQUESTS:
        got = READERS[reader](request, examples)
        if got == truth:
            out["correct"] += 1
        elif got == ASK:
            out["asked"] += 1
        else:
            out["wrong"] += 1
    return out
