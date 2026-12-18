"""A tiny pretend store: orders, parcels and help articles.

Everything lives in memory, so the agent behaves the same on
every laptop and every test is repeatable.
"""
import os
import time

from google.adk.tools import ToolContext
from opentelemetry import trace

tracer = trace.get_tracer("store")

ORDERS = {
    "A-1001": {"customer": "Asha", "item": "electric kettle",
               "amount": 1500, "status": "delivered",
               "delivered_on": "12 December"},
    "A-2002": {"customer": "Asha", "item": "42-inch TV",
               "amount": 42000, "status": "in transit"},
    "B-3003": {"customer": "Ravi", "item": "headphones",
               "amount": 850, "status": "delivered",
               "delivered_on": "9 December"},
    "C-4004": {"customer": "Meera", "item": "blender",
               "amount": 3200, "status": "cancelled"},
    "D-5005": {"customer": "Kiran", "item": "microwave oven",
               "amount": 6500, "status": "delivered",
               "delivered_on": "14 December"},
}

PARCELS = {
    "A-2002": {"status": "in transit", "now_at": "Pune hub",
               "expected": "20 December"},
}

HELP = {
    "returns": "Most items can be returned within 7 days "
               "of delivery, unused and in the box.",
    "refunds": "Approved refunds reach the original payment "
               "method within 5 working days.",
    "delivery": "Standard delivery takes 3 to 6 days. "
                "Express delivery takes 1 to 2 days.",
    "warranty": "Electronics have a 1 year warranty from the "
                "brand. Keep the invoice to claim it.",
}

AUTO_REFUND_LIMIT = 2000


def get_order(order_id: str) -> dict:
    """Look up an order by its id, for example A-1001."""
    key = order_id.strip().upper()
    order = ORDERS.get(key)
    if order is None:
        return {"error": f"No order {order_id}. "
                         "Ask the customer to check the id."}
    return {"order_id": key, **order}


def track_parcel(order_id: str) -> dict:
    """Where is the parcel of an order that is on its way?"""
    key = order_id.strip().upper()
    with tracer.start_as_current_span("courier") as span:
        span.set_attribute("store.order_id", key)
        # a slow courier service, switched on for the demo
        time.sleep(float(os.environ.get("SLOW_COURIER", "0")))
        found = key in PARCELS
        span.set_attribute("store.found", found)
    if not found:
        return {"error": f"No parcel on its way: {key}."}
    return {"order_id": key, **PARCELS[key]}


def refund(order_id: str, amount: int, reason: str,
           tool_context: ToolContext) -> dict:
    """Refund a delivered order (up to Rs 2000)."""
    key = order_id.strip().upper()
    order = ORDERS.get(key)
    if order is None or order["status"] != "delivered":
        return {"error": "Only delivered orders: no refund."}
    if amount > order["amount"]:
        return {"error": "More than the order total."}
    if amount > AUTO_REFUND_LIMIT:
        return {"error": "Above Rs 2000: needs a person."}
    done = tool_context.state.get("refunded", [])
    if key in done:
        return {"error": f"{key} was already refunded."}
    tool_context.state["refunded"] = done + [key]
    return {"refunded": amount, "receipt": f"R-{key}"}


def help_article(topic: str) -> dict:
    """Read the store's help article on a topic: returns,
    refunds, delivery or warranty."""
    for name, text in HELP.items():
        if name.rstrip("s") in topic.lower():
            return {"topic": name, "text": text}
    return {"error": "No article. Topics: " + ", ".join(HELP)}
