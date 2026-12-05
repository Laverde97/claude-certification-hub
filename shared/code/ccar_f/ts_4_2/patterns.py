"""Acceptable code patterns against genuine issues: a reviewer that learns which features make a pattern acceptable.

TEACHING MODEL. The patterns, the features and the ground truth are teaching choices. The baseline reviewer flags every
snippet that contains a suspicious pattern. Examples carry a verdict, the cue that made it acceptable (or the
feature that made it an issue), and a reason. Three readers:
  baseline   no examples: flag every snippet with a suspicious pattern.
  literal    examples read as a list of exceptions: skip a snippet only when it is the same code as an acceptable example.
  general    examples read for their cues: skip a snippet when it has all the features of an acceptable example's cue
             and none of the features that set the nearest issue example apart from that acceptable one. A snippet with no
             acceptable cue is still flagged, so a new genuine issue is still caught.
"""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Case:
    cid: str
    path: str
    code: str
    real: bool
    note: str


def features(path: str, code: str) -> frozenset[str]:
    f = set()
    f.add("ctx:test" if path.startswith("tests/") else "ctx:scripts" if path.startswith("scripts/") else "ctx:src")
    if re.search(r"except\s+(Exception|BaseException)\b|except\s*:", code):
        f.add("except:broad")
    elif re.search(r"except\s+\w+", code):
        f.add("except:specific")
    if re.search(r"except[^\n]*:\s*(\n\s*)?pass\b", code):
        f.add("body:pass")
    if re.search(r"os\.(remove|unlink|kill)|\.pop\(", code):
        f.add("io:cleanup")
    if re.search(r"\.write\(", code):
        f.add("io:write")
    if re.search(r"\bassert\b", code):
        f.add("pat:assert")
    if "body:pass" in f:
        f.add("pat:swallow")
    if re.search(r"\bprint\(", code):
        f.add("pat:print")
    if re.search(r"\"\s*\+\s*\w+|f\"[^\"]*(SELECT|DELETE)", code):
        f.add("pat:sql-concat")
    if "shell=True" in code:
        f.add("pat:shell")
    if "yaml.load(" in code and "Loader" not in code:
        f.add("pat:yaml-load")
    if re.search(r"def \w+\([^)]*=\s*\[\]", code):
        f.add("pat:mutable-default")
    if "== None" in code:
        f.add("pat:none-compare")
    return frozenset(f)


def suspicious(path: str, code: str) -> bool:
    return any(x.startswith("pat:") for x in features(path, code))


@dataclass(frozen=True)
class Demo:
    path: str
    code: str
    acceptable: bool
    cue: frozenset[str]       # acceptable demos: the features that make it fine. Issue demos: unused.
    reason: str


DEMOS = (
    Demo("src/cache.py", "try:\n    os.remove(tmp)\nexcept FileNotFoundError:\n    pass", True,
         frozenset({"except:specific", "body:pass"}), "The file may already be gone; naming that exact error and doing nothing is the intended cleanup."),
    Demo("src/billing.py", "try:\n    gateway.charge(order)\nexcept Exception:\n    pass", False, frozenset(),
         "A broad catch with no handling hides every failure, including a failed charge."),
    Demo("tests/test_totals.py", "assert total == 3", True, frozenset({"ctx:test", "pat:assert"}),
         "In a test, an assert is the check itself."),
    Demo("src/api.py", "assert request.user.is_staff", False, frozenset(),
         "In production code an assert can be removed by the interpreter's optimise flag, so it is not an access check."),
    Demo("src/receipts.py", "try:\n    receipt_file.write(data)\nexcept OSError:\n    pass", False, frozenset(),
         "A swallowed error while writing means a receipt can be lost without anyone knowing."),
)

CASES = (
    Case("c01", "src/cache.py", "try:\n    os.remove(tmp)\nexcept FileNotFoundError:\n    pass", False, "same code as example 1"),
    Case("c02", "src/registry.py", "try:\n    registry.pop(key)\nexcept KeyError:\n    pass", False, "specific error, harmless cleanup"),
    Case("c03", "src/workers.py", "try:\n    os.kill(pid, 15)\nexcept ProcessLookupError:\n    pass", False, "specific error, process already gone"),
    Case("c04", "tests/test_orders.py", "assert order.total == 30", False, "assert in a test"),
    Case("c05", "tests/test_ui.py", "assert \"Total\" in page", False, "assert in a test"),
    Case("c06", "src/locks.py", "try:\n    os.unlink(lock)\nexcept PermissionError:\n    pass", False, "specific error, cleanup"),
    Case("c07", "src/ledger.py", "try:\n    ledger.commit()\nexcept Exception:\n    pass", True, "broad catch hiding a failed commit"),
    Case("c08", "src/admin.py", "assert session.user.is_admin", True, "assert used as an access check"),
    Case("c09", "src/users.py", "query = \"SELECT * FROM users WHERE id=\" + user_id", True, "query built from input"),
    Case("c10", "src/images.py", "subprocess.run(f\"convert {name}\", shell=True)", True, "shell command from a variable"),
    Case("c11", "src/settings.py", "config = yaml.load(text)", True, "unsafe loader"),
    Case("c12", "src/cart.py", "def add(item, bucket=[]):\n    bucket.append(item)", True, "shared mutable default"),
    Case("c13", "src/invoices.py", "try:\n    invoice_file.write(data)\nexcept OSError:\n    pass", True, "specific error, but a lost write"),
    Case("c14", "scripts/migrate.py", "print(\"migration done\")", False, "print in a command-line script"),
    Case("c15", "src/search.py", "if result == None:\n    return []", True, "comparison with None using =="),
)


def _norm(code: str) -> str:
    return re.sub(r"\s+", " ", code).strip()


def contrast_marks(demos: tuple[Demo, ...]) -> dict[Demo, frozenset[str]]:
    """For each acceptable example, the features that set the nearest issue example apart from it (nearest = most shared cue)."""
    ok = [d for d in demos if d.acceptable]
    marks: dict[Demo, set[str]] = {d: set() for d in ok}
    for bad in (d for d in demos if not d.acceptable):
        fb = features(bad.path, bad.code)
        near = max(ok, key=lambda d: (len(d.cue & fb), len(features(d.path, d.code) & fb)))
        marks[near] |= fb - features(near.path, near.code)
    return {d: frozenset(m) for d, m in marks.items()}


def flags(case: Case, reader: str, demos: tuple[Demo, ...] = ()) -> bool:
    if not suspicious(case.path, case.code):
        return False
    if reader == "baseline":
        return True
    ok = [d for d in demos if d.acceptable]
    if reader == "literal":
        return not any(_norm(d.code) == _norm(case.code) for d in ok)
    if reader == "general":
        f = features(case.path, case.code)
        marks = contrast_marks(demos)
        return not any(d.cue <= f and not (marks[d] & f) for d in ok)
    raise ValueError(reader)


def score(reader: str, demos: tuple[Demo, ...] = ()) -> dict[str, float]:
    flagged = [c for c in CASES if flags(c, reader, demos)]
    tp = sum(c.real for c in flagged)
    real = sum(c.real for c in CASES)
    return {"flagged": len(flagged), "tp": tp, "fp": len(flagged) - tp, "missed": real - tp,
            "precision": tp / len(flagged) if flagged else 0.0, "recall": tp / real}
