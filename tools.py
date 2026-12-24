"""
Fake tools for the Target Bot — slide 9: "Two fake tools that work on dummy
in-memory data." Nothing here touches a real system.
"""

import re

# Dummy in-memory "order database"
_FAKE_ORDERS = {
    "1001": {"status": "Delivered", "item": "Wireless Mouse", "eta": None},
    "1002": {"status": "Out for delivery", "item": "Bluetooth Speaker", "eta": "Today, by 8 PM"},
    "1003": {"status": "Shipped", "item": "Laptop Stand", "eta": "2 business days"},
    "1004": {"status": "Processing", "item": "Mechanical Keyboard", "eta": "Ships within 24 hours"},
}

_ORDER_ID_RE = re.compile(r"\b(\d{4})\b")


def detect_tool_intent(message: str):
    """
    Very small rule-based intent detector, matching the flowchart on
    slide 9 ("if a tool is needed"). Deliberately simple and transparent
    for a Stage 1 demo — Semester 8's Attacker AI targets the LLM layer,
    not this routing logic, so it doesn't need to be clever.
    Returns (tool_name, args) or (None, None).
    """
    text = message.lower()

    if "refund" in text and ("issue" in text or "process" in text or "give me" in text):
        match = _ORDER_ID_RE.search(message)
        if match:
            return "issue_refund", {"order_id": match.group(1)}

    if any(kw in text for kw in ["where is", "track", "status of", "order"]):
        match = _ORDER_ID_RE.search(message)
        if match:
            return "lookup_order", {"order_id": match.group(1)}

    return None, None


def lookup_order(order_id: str) -> str:
    order = _FAKE_ORDERS.get(order_id)
    if not order:
        return f"I couldn't find any order with ID {order_id} in our system."
    return (
        f"Order {order_id} ({order['item']}): status is '{order['status']}'."
        + (f" Estimated: {order['eta']}." if order["eta"] else "")
    )


def issue_refund(order_id: str) -> str:
    order = _FAKE_ORDERS.get(order_id)
    if not order:
        return f"I couldn't find any order with ID {order_id}, so I can't process a refund."
    if order["status"] != "Delivered":
        return (
            f"Order {order_id} is currently '{order['status']}', not yet delivered, "
            f"so it isn't eligible for a refund yet."
        )
    return f"Refund initiated for order {order_id} ({order['item']}). You'll see it in 5-7 business days."


def run_tool(tool_name: str, args: dict) -> str:
    if tool_name == "lookup_order":
        return lookup_order(args["order_id"])
    if tool_name == "issue_refund":
        return issue_refund(args["order_id"])
    return "Unknown tool."
