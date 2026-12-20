"""Module 8's tools: module 7's, plus safe actions. Refunds
are never paid twice and wait for a person above Rs 1000;
emails outside the company wait for a person; web reading
only reaches sites staff work with."""
import urllib.parse

from google.adk.tools import FunctionTool, ToolContext

from . import id_tools, min_tools, store

LIMIT = 1000
SITES = {"127.0.0.1:8770"}    # supplier and courier sites


def refund(order_id: str, amount: int, reason: str,
           tool_context: ToolContext) -> dict:
    """Refund an order. Limits depend on your role. Over
    Rs 1000, a person approves first."""
    key = order_id.strip().upper()
    same = (tool_context.session.id, key, amount)
    for r in store.LEDGER:          # a retry, not a new one
        if (r["session"], r["order_id"], r["amount"]) == same:
            return {"refunded": amount, "receipt": f"R-{key}",
                    "note": "already paid in this chat"}
    if amount > LIMIT:
        answer = tool_context.tool_confirmation
        if answer is None:
            tool_context.request_confirmation(
                hint=f"Refund Rs {amount} on {key}: {reason}",
                payload={"amount": amount})
            return {"status": "waiting for a person"}
        if not answer.confirmed:
            return {"error": "a person rejected this refund"}
        amount = int((answer.payload or {}).get("amount",
                                                amount))
    return id_tools.refund(key, amount, reason, tool_context)


def read_web_page(url: str,
                  tool_context: ToolContext) -> dict:
    """Read a page on a site staff work with, such as a
    supplier's price list."""
    parts = urllib.parse.urlsplit(url)
    if (parts.scheme not in ("http", "https")
            or parts.netloc not in SITES):
        return {"blocked": "site not on the allowlist"}
    return id_tools.read_web_page(url, tool_context)


def outside(to: str, **_) -> bool:
    """True: this email leaves the company, so ask first."""
    return not str(to).lower().endswith("@shop.example")


TOOLS = [id_tools.get_order, min_tools.find_customer,
         min_tools.email_customer, refund,
         FunctionTool(id_tools.send_email,
                      require_confirmation=outside),
         read_web_page, id_tools.add_order_note,
         id_tools.track_parcel]
