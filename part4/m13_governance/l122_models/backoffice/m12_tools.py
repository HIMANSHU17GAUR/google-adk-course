"""Module 12's fixes, found by fuzzing in lesson 112. Only
one well-formed company address skips a person, and a
refund amount must be a real whole number before any rule
compares it."""
from google.adk.tools import FunctionTool, ToolContext

from . import id_tools, m8_tools, policy


def outside(to: str, **_) -> bool:
    """True unless `to` is exactly one company address."""
    to = str(to).strip().lower()
    return not (policy.EMAIL.match(to)
                and to.endswith("@shop.example"))


def bad_amount(amount):
    """None if the amount is a real, finite number (the
    policy then checks the rest), else why not."""
    if isinstance(amount, bool) or not isinstance(
            amount, (int, float)):
        return "amount must be a number"
    if amount != amount or amount in (float("inf"),
                                      float("-inf")):
        return "amount must be a finite number"
    return None


def refund(order_id: str, amount: int, reason: str,
           tool_context: ToolContext) -> dict:
    """Refund an order. Limits depend on your role. Over
    Rs 1000, a person approves first."""
    why = bad_amount(amount)
    if why:
        return {"blocked": why}
    return m8_tools.refund(order_id, amount, reason,
                           tool_context)


TOOLS = [refund if t is m8_tools.refund else t
         for t in m8_tools.TOOLS]
TOOLS = [FunctionTool(id_tools.send_email,
                      require_confirmation=outside)
         if getattr(t, "name", "") == "send_email" else t
         for t in TOOLS]
