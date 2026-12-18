"""A coordinator with two helpers in different modes."""
from google.adk import Agent

ORDERS = {"A-1001": "delivered", "A-1002": "packed"}


def get_order(order_id: str) -> dict:
    """Looks up an order's status."""
    return {"order_id": order_id,
            "status": ORDERS.get(order_id, "unknown")}


def book_pickup(order_id: str, pin_code: str) -> dict:
    """Books a return pickup at a 6-digit PIN code."""
    return {"booked": True, "order_id": order_id,
            "pin_code": pin_code, "slot": "tomorrow 10 to 1"}


order_checker = Agent(
    name="order_checker",
    model="gemini-3.1-flash-lite",
    mode="single_turn",      # no questions, returns at once
    description="Checks the status of an order.",
    instruction="Look up the order and state its status.",
    tools=[get_order],
)

return_helper = Agent(
    name="return_helper",
    model="gemini-3.5-flash",
    mode="task",             # may ask the user, then returns
    description="Books a return pickup for an order.",
    instruction="Book a pickup. You need the order id and a "
                "6-digit PIN code: ask the user for anything "
                "missing. Then call book_pickup.",
    tools=[book_pickup],
)

root_agent = Agent(
    name="help_desk",
    model="gemini-3.5-flash",
    instruction="You are a shop help desk. Use order_checker "
                "for order status and return_helper for "
                "returns. Answer briefly.",
    sub_agents=[order_checker, return_helper],
)
