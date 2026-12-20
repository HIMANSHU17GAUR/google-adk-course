"""Lesson 52's tools: the same store, but every decision is
made by the Cedar policy engine, with the authenticated
user, the resource, and the context (amount, time)."""
import time

from google.adk.tools import ToolContext

from . import authz, id_tools, store


def _ask(tool_context, action, kind, key, **context):
    context.setdefault("hour", time.localtime().tm_hour)
    context.setdefault("amount", 0)
    ok, why = authz.check(tool_context.user_id, action, kind,
                          key, **context)
    if ok:
        return None
    because = ", ".join(why) or "no permit matched"
    return {"blocked": f"policy said no ({because})"}


def refund(order_id: str, amount: int, reason: str,
           tool_context: ToolContext) -> dict:
    """Refund an order, if policy allows."""
    key = order_id.strip().upper()
    if key not in store.ORDERS:
        return {"error": f"No order {order_id}."}
    return (_ask(tool_context, "refund", "Order", key,
                 amount=int(amount))
            or store.pay_refund(key, amount, reason,
                                tool_context.user_id,
                                tool_context.session.id))


def find_customer(query: str,
                  tool_context: ToolContext) -> dict:
    """Find a customer by id, name or email."""
    found = store.find_customer(query)
    if "error" in found:
        return found
    return (_ask(tool_context, "read_customer", "Customer",
                 found["customer_id"])
            or found)


TOOLS = [id_tools.get_order, find_customer, refund,
         id_tools.send_email, id_tools.add_order_note]
