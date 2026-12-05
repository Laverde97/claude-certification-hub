"""A mock reviewer whose output format depends on the examples in its prompt.

TEACHING MODEL. Every figure here is a teaching choice, not a measurement of Claude. The mock has no instructions
parser: "detailed instructions alone" means the format is under-determined, so the style of each finding comes from a
fixed table of slots (3 of 8 happen to match the target). When examples are present the mock reads the STYLE of each
rendered example (it parses the text, it does not read a label) and copies it. A single example is sometimes ignored
and two examples slightly less often (the lapse tables), which is why the unit teaches 2 to 4. Examples that disagree
produce output that disagrees. If every example shows the same severity, the mock copies that value onto nearly every
finding: a surface feature of the examples taking over a judgement.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

SEVERITIES = ("low", "medium", "high", "critical")
STYLES = ("target", "prose", "no-fix", "no-location", "loose-severity")
INSTRUCTIONS = "Report each finding with its location, the issue, a severity (low, medium, high or critical) and a suggested fix."
SLOTS_NO_EXAMPLES = ("target", "prose", "no-fix", "target", "loose-severity", "no-location", "prose", "target")
LAPSE_SLOTS = {1: (1, 4), 2: (5,)}   # slots in which the mock ignores its examples; 3 or more examples: none


@dataclass(frozen=True)
class Issue:
    iid: str
    path: str
    line: int
    problem: str
    severity: str
    fix: str


ISSUES = (
    Issue("i01", "src/orders.py", 42, "Total is computed before the discount is applied", "medium", "Apply the discount first"),
    Issue("i02", "src/auth.py", 88, "Password compared with ==, which leaks timing", "high", "Use a constant-time comparison"),
    Issue("i03", "src/cache.py", 17, "Cache key omits the locale", "medium", "Add the locale to the key"),
    Issue("i04", "src/report.py", 130, "Loop re-reads the file on every iteration", "low", "Read once before the loop"),
    Issue("i05", "src/api.py", 56, "Admin route has no permission check", "critical", "Require the admin role"),
    Issue("i06", "src/jobs.py", 9, "Retry has no upper limit", "high", "Cap retries at 5"),
    Issue("i07", "src/format.py", 71, "Timeout given in seconds, caller expects milliseconds", "medium", "Convert the unit"),
    Issue("i08", "src/db.py", 24, "Connection is never closed on error", "high", "Close it in a finally block"),
    Issue("i09", "src/util.py", 5, "Unused import", "low", "Remove the import"),
    Issue("i10", "src/upload.py", 63, "File name from the request is used as a path", "critical", "Validate and normalise the name"),
    Issue("i11", "src/search.py", 38, "Empty query returns every record", "medium", "Return no results for an empty query"),
    Issue("i12", "src/mail.py", 112, "Exception is caught and ignored", "high", "Log it and re-raise"),
)
# Demonstration issues: never part of the test set, one per severity level.
DEMOS = (
    Issue("d1", "src/tax.py", 20, "Rounding applied before summing", "low", "Round after the sum"),
    Issue("d2", "src/stock.py", 33, "Stock can go negative", "medium", "Reject the order when stock is zero"),
    Issue("d3", "src/session.py", 14, "Token is written to the log", "high", "Remove it from the log line"),
    Issue("d4", "src/pay.py", 91, "Charge can run twice on retry", "critical", "Use an idempotency key"),
)
# Three demonstrations that all happen to be "high".
DEMOS_HIGH = (
    Issue("h1", "src/session.py", 14, "Token is written to the log", "high", "Remove it from the log line"),
    Issue("h2", "src/auth.py", 61, "Reset link never expires", "high", "Add an expiry"),
    Issue("h3", "src/jobs.py", 47, "Worker retries forever", "high", "Cap the retries"),
)

_TARGET = re.compile(r"^(?P<path>[\w./-]+):(?P<line>\d+) \| (?P<problem>[^|]+) \| severity: (?P<sev>\w+) \| fix: (?P<fix>.+)$")


def render(issue: Issue, style: str) -> str:
    where = f"{issue.path}:{issue.line}"
    if style == "target":
        return f"{where} | {issue.problem} | severity: {issue.severity} | fix: {issue.fix}"
    if style == "prose":
        return f"In {issue.path} there may be a problem: {issue.problem.lower()}. It might be worth a look."
    if style == "no-fix":
        return f"{where} | {issue.problem} | severity: {issue.severity}"
    if style == "no-location":
        return f"{issue.problem} | severity: {issue.severity} | fix: {issue.fix}"
    if style == "loose-severity":
        return f"{where} | {issue.problem} | severity: serious | fix: {issue.fix}"
    raise ValueError(style)


def conforms(text: str) -> bool:
    m = _TARGET.match(text)
    return bool(m) and m["sev"] in SEVERITIES


def detect_style(text: str) -> str:
    """Read the style of a rendered text. This is how the mock 'sees' an example."""
    if conforms(text):
        return "target"
    m = re.match(r"^[\w./-]+:\d+ \| ", text)
    if m and "severity: serious" in text:
        return "loose-severity"
    if m and "fix:" not in text:
        return "no-fix"
    if not m and text.count(" | ") == 2:
        return "no-location"
    return "prose"


def severity_of(text: str) -> str | None:
    m = re.search(r"severity: (\w+)", text)
    return m.group(1) if m else None


def produce(issue: Issue, index: int, run: int, examples: tuple[str, ...] = ()) -> str:
    """One finding, as the mock writes it, given the rendered examples in the prompt."""
    slot = (3 * index + 5 * run) % 8
    n = len(examples)
    if n == 0 or slot in LAPSE_SLOTS.get(n, ()):
        return render(issue, SLOTS_NO_EXAMPLES[slot])
    style = detect_style(examples[(index + run) % n])
    shown = {severity_of(e) for e in examples}
    out = render(issue, style)
    if len(shown) == 1 and None not in shown and "severity:" in out:   # every example shows one value: it is copied
        out = re.sub(r"severity: \w+", f"severity: {next(iter(shown))}", out)
    return out


def run_all(examples: tuple[str, ...] = (), runs: int = 5) -> list[tuple[Issue, str]]:
    return [(issue, produce(issue, i, r, examples)) for r in range(runs) for i, issue in enumerate(ISSUES)]


def conformance_rate(outputs: list[tuple[Issue, str]]) -> float:
    return sum(conforms(t) for _, t in outputs) / len(outputs)


def severity_accuracy(outputs: list[tuple[Issue, str]]) -> float:
    return sum(severity_of(t) == i.severity for i, t in outputs) / len(outputs)


def demo_texts(ids: tuple[str, ...], style: str = "target") -> tuple[str, ...]:
    by = {d.iid: d for d in DEMOS + DEMOS_HIGH}
    return tuple(render(by[i], style) for i in ids)
