"""Tools for the help desk. Pretend data, real patterns."""
from google.adk.tools import ToolContext

ORDERS = {
    "A1001": {"item": "Wireless earbuds",
              "delivery": "delivered", "price_inr": 2499},
    "A1002": {"item": "Office chair", "delivery": "delayed",
              "price_inr": 7999, "new_date": "in 3 days"},
}


def lookup_order(order_id: str,
                 tool_context: ToolContext) -> dict:
    """Find an order by its id.

    Args:
        order_id: Order id, for example "A1001".
    """
    order = ORDERS.get(order_id.strip().upper())
    if order is None:
        return {"status": "error",
                "message": f"No order {order_id}. Ids look "
                           "like A1001."}
    tool_context.state["last_order_id"] = order_id.upper()
    return {"status": "ok", "order_id": order_id.upper(),
            **order}


def create_ticket(order_id: str, problem: str,
                  tool_context: ToolContext) -> dict:
    """Open a support ticket for a person to handle.

    Args:
        order_id: Order id, for example "A1002".
        problem: One sentence describing the problem.
    """
    tickets = list(tool_context.state.get("tickets", []))
    ticket_id = f"T-{len(tickets) + 101}"
    tickets.append({"id": ticket_id, "order": order_id,
                    "problem": problem})
    tool_context.state["tickets"] = tickets
    return {"status": "created", "ticket_id": ticket_id}


def save_customer_name(name: str,
                       tool_context: ToolContext) -> dict:
    """Remember the customer's first name for next time.

    Args:
        name: First name, for example "Asha".
    """
    tool_context.state["user:name"] = name
    return {"status": "ok"}
