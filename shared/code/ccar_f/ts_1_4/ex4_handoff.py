"""Example 4 — escalating to a human with a structured handoff summary.

Run: python3 -m ccar_f.ts_1_4.ex4_handoff

The refund for BR-5003 (950.00) exceeds the limit an agent may approve: the gate blocks it,
so the case goes to a human who does NOT have the conversation transcript. A one-line note
forces them to start over; a structured summary compiled from what the workflow actually
found and did (customer id, issue, root cause, actions taken, refund amount, recommended
action) lets them act at once. The check reports which required fields are missing.
"""
from __future__ import annotations

import sys

from .workflow import DATA, HandoffSummary, State, compile_handoff, execute, resolve_multi_concern


def main(argv: list[str]) -> None:
    state = State()
    for name, args in (("get_customer", {"email": "ana@example.org"}), ("lookup_order", {"order_id": "BR-5003"}),
                       ("process_refund", {"order_id": "BR-5003", "amount": 950.0})):
        content, blocked = execute(name, args, state, enforce=True)
        if blocked:
            print(f"[gate] {name} blocked: {'; '.join(content['missing_prerequisites'])}")
    item = resolve_multi_concern("ana@example.org", [{"kind": "damaged item", "order_id": "BR-5003"}])["items"][0]
    good = compile_handoff(state.verified_customer_id, item, DATA["orders"]["BR-5003"], state.executed)
    vague = HandoffSummary(customer_id="", issue="customer wants a refund, see chat", root_cause="",
                           actions_taken=[], refund_amount=None, recommended_action="")
    for label, h in (("one-line note", vague), ("compiled     ", good)):
        print(f"[{label}] problems: {', '.join(h.problems()) or 'none'}")
    print(f"[handoff json] {good.to_json()}")


if __name__ == "__main__":
    main(sys.argv[1:])
