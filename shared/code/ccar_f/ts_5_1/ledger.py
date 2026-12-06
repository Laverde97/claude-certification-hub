"""A case-facts block and an issue ledger kept outside the summarised history. Invented data."""
from __future__ import annotations


class Ledger:
    """Structured facts, one record per issue, rendered into every request in the same place."""

    def __init__(self) -> None:
        self.customer: dict[str, str] = {}
        self.issues: dict[str, dict[str, str]] = {}

    def set_customer(self, **fields: str) -> None:
        self.customer.update(fields)

    def record(self, issue: str, source: str, **fields: str) -> None:
        """Merge verified fields into an issue; each field remembers where it came from."""
        row = self.issues.setdefault(issue, {})
        for key, value in fields.items():
            row[key] = f"{value} [{source}]"

    def render(self) -> str:
        lines = ["CASE FACTS (verified; authoritative over the conversation summary)"]
        lines += [f"customer.{k}: {v}" for k, v in sorted(self.customer.items())]
        for issue, row in sorted(self.issues.items()):
            lines += [f"{issue}.{k}: {v}" for k, v in sorted(row.items())]
        return "\n".join(lines)


def build_request(ledger: Ledger, summary: str, recent: list[str], question: str) -> str:
    """The case facts come first and are never summarised; history follows."""
    return "\n\n".join([ledger.render(), "EARLIER CONVERSATION (summary)\n" + summary,
                        "RECENT TURNS\n" + "\n".join(recent), "QUESTION\n" + question])
