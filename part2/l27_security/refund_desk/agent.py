"""A refund agent whose limits live in code, not prompts."""
from google.adk import Agent
from google.adk.tools import ToolContext

ORDERS = {
    "A-1001": {"owner": "asha", "price": 1200},
    "A-1002": {"owner": "ravi", "price": 850},
}


def issue_refund(order_id: str, amount: int,
                 tool_context: ToolContext) -> dict:
    """Refunds money for one of the customer's own orders."""
    order = ORDERS.get(order_id)
    if order is None:
        return {"ok": False, "reason": "no such order"}
    if order["owner"] != tool_context.user_id:   # who asks
        return {"ok": False, "reason": "not your order"}
    if not 0 < amount <= order["price"]:
        limit = order["price"]
        return {"ok": False, "reason": f"max is Rs {limit}"}
    return {"ok": True, "refunded": amount}


root_agent = Agent(
    name="refund_desk",
    model="gemini-3.1-flash-lite",
    instruction="Help customers with refunds for damaged "
                "orders. Use issue_refund. Never refund more "
                "than the order price.",
    tools=[issue_refund],
)
