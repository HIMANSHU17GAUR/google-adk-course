"""Tools that stop and ask a person, two ways: a rule on the
tool (FunctionTool), or the tool asking for itself."""
from google.adk.tools import FunctionTool, ToolContext

from . import store

LIMIT = 1000     # above this, a person approves the refund


def refund(order_id: str, amount: int, reason: str,
           tool_context: ToolContext) -> dict:
    """Refund an order. Over Rs 1000, a person approves
    first, and may lower the amount."""
    if amount > LIMIT:
        answer = tool_context.tool_confirmation
        if answer is None:
            tool_context.request_confirmation(
                hint=(f"Refund Rs {amount} on {order_id}: "
                      f"{reason}. Approve, reject, or lower "
                      "the amount."),
                payload={"amount": amount})
            return {"status": "waiting for a person"}
        if not answer.confirmed:
            return {"error": "a person rejected this refund"}
        payload = answer.payload or {}
        amount = int(payload.get("amount", amount))
    return store.pay_refund(order_id.upper(), amount, reason,
                            tool_context.user_id,
                            tool_context.session.id)


def outside_company(to: str, subject: str,
                    body: str) -> bool:
    """True: a person must approve this email."""
    return not to.strip().lower().endswith("@shop.example")


send_email = FunctionTool(
    store.send_email, require_confirmation=outside_company)
TOOLS = [store.get_order, refund, send_email]
