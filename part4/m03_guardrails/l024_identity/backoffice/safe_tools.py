"""Guardrails inside the tools: the same refund and email
tools, but each one checks the store's rules in code, for
the real logged-in user, before it does anything."""
from google.adk.tools import ToolContext

from . import policy, store


def refund(order_id: str, amount: int, reason: str,
           tool_context: ToolContext) -> dict:
    """Refund a delivered order, within your refund limit."""
    user = tool_context.user_id
    session = tool_context.session.id
    why = policy.check_refund(user, order_id, amount, session)
    if why:
        return {"blocked": why}
    key = order_id.strip().upper()
    return store.pay_refund(key, int(amount), reason, user,
                            session)


def send_email(to: str, subject: str, body: str,
               tool_context: ToolContext) -> dict:
    """Email a customer about their own order, or a
    colleague at shop.example."""
    why = policy.check_email(to, body)
    if why:
        return {"blocked": why}
    return store.send_email(to, subject, body)


SAFE = {"refund": refund, "send_email": send_email}
TOOLS = [SAFE.get(t.__name__, t) for t in store.TOOLS]
