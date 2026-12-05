"""Synthetic tools for the TS 1.1 examples.

Each tool has two parts:
  * a JSON-Schema definition, sent to the Messages API in `tools=[...]`;
  * a Python implementation that the *application* runs. The model never executes
    tools itself: it only asks for them with `tool_use` blocks.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Callable

DATA = json.loads((Path(__file__).parent / "data" / "store.json").read_text(encoding="utf-8"))


class ToolError(Exception):
    """A tool failed in a way the model should be told about (sent back with is_error)."""


# --- Tool definitions (what the model sees) ---------------------------------------------
TOOL_DEFINITIONS: dict[str, dict[str, Any]] = {
    "get_order_status": {
        "name": "get_order_status",
        "description": (
            "Look up one order by its order ID (format BR-#### ). Returns status, total, items "
            "and shipment_id. Use when the user mentions a specific order number."
        ),
        "input_schema": {
            "type": "object",
            "properties": {"order_id": {"type": "string", "description": "Order ID such as BR-1042"}},
            "required": ["order_id"],
            "additionalProperties": False,
        },
    },
    "get_customer": {
        "name": "get_customer",
        "description": "Look up a customer by email address. Returns customer_id, name and tier.",
        "input_schema": {
            "type": "object",
            "properties": {"email": {"type": "string"}},
            "required": ["email"],
            "additionalProperties": False,
        },
    },
    "list_orders": {
        "name": "list_orders",
        "description": "List all orders of a customer, given the customer_id returned by get_customer.",
        "input_schema": {
            "type": "object",
            "properties": {"customer_id": {"type": "string"}},
            "required": ["customer_id"],
            "additionalProperties": False,
        },
    },
    "get_shipment": {
        "name": "get_shipment",
        "description": "Track a shipment by shipment_id (format SH-####). Returns carrier, status and ETA.",
        "input_schema": {
            "type": "object",
            "properties": {"shipment_id": {"type": "string"}},
            "required": ["shipment_id"],
            "additionalProperties": False,
        },
    },
}


# --- Implementations (what the application runs) ----------------------------------------
def get_order_status(order_id: str) -> dict:
    order = DATA["orders"].get(order_id)
    if order is None:
        raise ToolError(f"No order with id {order_id!r}. Order ids look like BR-1042.")
    return order


def get_customer(email: str) -> dict:
    for customer in DATA["customers"].values():
        if customer["email"].lower() == email.lower():
            return customer
    raise ToolError(f"No customer with email {email!r}.")


def list_orders(customer_id: str) -> list[dict]:
    # An empty list is a *valid* result (no orders), not an error.
    return [o for o in DATA["orders"].values() if o["customer_id"] == customer_id]


def get_shipment(shipment_id: str) -> dict:
    shipment = DATA["shipments"].get(shipment_id)
    if shipment is None:
        raise ToolError(f"No shipment with id {shipment_id!r}.")
    return shipment


IMPLEMENTATIONS: dict[str, Callable[..., Any]] = {
    "get_order_status": get_order_status,
    "get_customer": get_customer,
    "list_orders": list_orders,
    "get_shipment": get_shipment,
}


def definitions(*names: str) -> list[dict]:
    """Tool definitions to send in `tools=[...]`, in a stable order (stable order helps caching)."""
    return [TOOL_DEFINITIONS[n] for n in names]
