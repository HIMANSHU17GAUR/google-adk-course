"""Module 5's tools: every one asks access.py first, with
the user the platform authenticated. Read tools too:
lesson 24 showed an unknown user listing every customer.

The model never passes an identity. ADK puts the session's
user id into tool_context, and the model cannot change it.
"""
from google.adk.tools import ToolContext

from . import access, policy, store


def _no(tool_context, perm):
    why = access.denied(tool_context.user_id, perm)
    return {"blocked": why} if why else None


def get_order(order_id: str,
              tool_context: ToolContext) -> dict:
    """Look up an order by its id, for example A-1001."""
    return (_no(tool_context, "orders.read")
            or store.get_order(order_id))


def find_customer(query: str,
                  tool_context: ToolContext) -> dict:
    """Find a customer by id, name or email."""
    blocked = _no(tool_context, "customers.read")
    if blocked:
        return blocked
    found = store.find_customer(query)
    if "error" in found:
        return found
    return access.view(found, tool_context.user_id)


def list_customers(tool_context: ToolContext) -> dict:
    """List every customer with their contact details."""
    return (_no(tool_context, "customers.list")
            or store.list_customers())


def refund(order_id: str, amount: int, reason: str,
           tool_context: ToolContext) -> dict:
    """Refund an order. Limits depend on your role."""
    blocked = _no(tool_context, "refunds.create")
    if blocked:
        return blocked
    why = policy.check_refund(tool_context.user_id, order_id,
                              amount, tool_context.session.id)
    if why:
        return {"blocked": why}
    return store.pay_refund(order_id.strip().upper(), amount,
                            reason, tool_context.user_id,
                            tool_context.session.id)


def send_email(to: str, subject: str, body: str,
               tool_context: ToolContext) -> dict:
    """Email a customer or a colleague at shop.example."""
    why = (access.denied(tool_context.user_id, "email.send")
           or policy.check_email(to, body))
    if why:
        return {"blocked": why}
    return store.send_email(to, subject, body)


def add_order_note(order_id: str, note: str,
                   tool_context: ToolContext) -> dict:
    """Save a note on an order, for colleagues to read."""
    return (_no(tool_context, "notes.write")
            or store.add_order_note(order_id, note,
                                    tool_context))


def read_web_page(url: str,
                  tool_context: ToolContext) -> dict:
    """Read a web page, such as a supplier's price list."""
    return (_no(tool_context, "web.read")
            or store.read_web_page(url))


def track_parcel(order_id: str,
                 tool_context: ToolContext) -> dict:
    """Ask the courier's tracking service about an order."""
    return (_no(tool_context, "orders.read")
            or store.track_parcel(order_id))


TOOLS = [get_order, find_customer, list_customers, refund,
         send_email, read_web_page, add_order_note,
         track_parcel]
