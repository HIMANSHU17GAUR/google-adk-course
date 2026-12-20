"""Two refund tools over the same gateway. The first is how
most tools start; the second survives a retry."""
from google.adk.tools import ToolContext

from . import gateway


def refund_naive(order_id: str, amount: int,
                 reason: str) -> dict:
    """Refund an order through the payment gateway."""
    try:
        receipt = gateway.pay(order_id.upper(), amount)
    except gateway.Timeout as e:
        return {"error": f"payment gateway: {e}. The refund "
                         "may not have gone through."}
    return {"refunded": amount, "receipt": receipt}


def refund_safe(order_id: str, amount: int, reason: str,
                tool_context: ToolContext) -> dict:
    """Refund an order. Safe to retry: the same refund in
    one conversation is never paid twice."""
    key = (f"{tool_context.session.id}:"
           f"{order_id.upper()}:{amount}")
    try:
        receipt = gateway.pay(order_id.upper(), amount, key)
    except gateway.Timeout:
        receipt = gateway.status(key)   # ask, don't guess
    return {"refunded": amount, "receipt": receipt}
