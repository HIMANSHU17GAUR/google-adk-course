"""Data minimisation: each tool returns only what its task
needs. Contact details never reach the model; a separate
tool sends the email to the address on file."""
from google.adk.tools import ToolContext

from . import id_tools, store
from .access import denied


def find_customer(query: str,
                  tool_context: ToolContext) -> dict:
    """Find a customer by id, name or email. Returns the id,
    name and city only."""
    found = id_tools.find_customer(query, tool_context)
    if "customer_id" not in found:
        return found
    keep = ("customer_id", "name", "city")
    return {k: found[k] for k in keep if k in found}


def email_customer(customer_id: str, subject: str, body: str,
                   tool_context: ToolContext) -> dict:
    """Email a customer at the address on file. The address
    is never shown."""
    why = denied(tool_context.user_id, "email.send")
    if why:
        return {"blocked": why}
    c = store.CUSTOMERS.get(customer_id.strip().upper())
    if not c:
        return {"error": f"No customer {customer_id}."}
    store.send_email(c["email"], subject, body)
    return {"sent": True, "to_customer": customer_id}


TOOLS = [id_tools.get_order, find_customer, email_customer,
         id_tools.refund, id_tools.send_email,
         id_tools.read_web_page, id_tools.add_order_note,
         id_tools.track_parcel]
