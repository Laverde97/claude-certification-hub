"""Example 6: a mock approval and clarification gate with the documented limits."""
from __future__ import annotations

import sys

from .gate import can_use_tool

TWO_RECORDS = {"questions": [{"question": "Which tenant record is meant?", "header": "Record",
                              "options": [{"label": "Quay House 4B"}, {"label": "Mill Court 12A"}], "multiSelect": False}]}
TOO_MANY = {"questions": [{"question": "Which one?", "header": "Record",
                           "options": [{"label": str(i)} for i in range(5)], "multiSelect": False}]}
LONG_HEADER = {"questions": [{"question": "Which one?", "header": "Tenant record choice",
                              "options": [{"label": "A"}, {"label": "B"}], "multiSelect": False}]}


def main(argv: list[str] | None = None) -> None:
    cases = [
        ("question from the main agent", "AskUserQuestion", TWO_RECORDS, False),
        ("question with 5 options", "AskUserQuestion", TOO_MANY, False),
        ("question with a 20-character header", "AskUserQuestion", LONG_HEADER, False),
        ("same question from a subagent", "AskUserQuestion", TWO_RECORDS, True),
        ("approved tool", "read_tickets", {}, False),
        ("tool nobody approved", "send_notice", {}, False),
    ]
    for label, tool, tool_input, sub in cases:
        print(f"{label:<38} -> {can_use_tool(tool, tool_input, {'read_tickets'}, sub)}")


if __name__ == "__main__":
    main(sys.argv[1:])
