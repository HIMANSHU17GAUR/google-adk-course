"""Approvals that outlive one conversation: a ticket, another
person's decision, and a check again at payment time."""
import json
import time

from google.adk.tools import LongRunningFunctionTool
from google.adk.tools import ToolContext

from . import access, id_tools, store

FILE = store.LESSON / "runs" / "approvals.json"


def _load():
    if not FILE.exists():
        return {}
    return json.loads(FILE.read_text())


def _save(tickets):
    FILE.parent.mkdir(exist_ok=True)
    FILE.write_text(json.dumps(tickets, indent=1))


def ask_manager(order_id: str, amount: int, reason: str,
                tool_context: ToolContext) -> dict:
    """Ask a manager to approve a refund above your limit.
    Returns a ticket at once; the decision comes later."""
    tickets = _load()
    ticket = f"T-{len(tickets) + 1:03d}"
    tickets[ticket] = {
        "order_id": order_id.strip().upper(),
        "amount": amount, "reason": reason,
        "status": "pending",
        "requested_by": tool_context.user_id}
    _save(tickets)
    return {"status": "pending", "ticket": ticket}


def approve(ticket, approver):
    """The approval app calls this. The model never can."""
    tickets = _load()
    t = tickets.get(ticket)
    if t is None:
        return f"no ticket {ticket}"
    if approver == t["requested_by"]:
        return "you cannot approve your own request"
    role = access.role(approver)
    if role != "manager":
        return f"a {role} may not approve refunds"
    if t["status"] != "pending":
        return f"{ticket} is already {t['status']}"
    t.update(status="approved", approved_by=approver,
             at=round(time.time()))
    _save(tickets)
    return None


def pay_approved(ticket: str,
                 tool_context: ToolContext) -> dict:
    """Pay a refund that a manager has approved."""
    tickets = _load()
    t = tickets.get(ticket.strip().upper())
    if t is None or t["status"] != "approved":
        return {"blocked": f"{ticket} is not an approved "
                           "ticket waiting to be paid"}
    if t["requested_by"] != tool_context.user_id:
        return {"blocked": "only the person who asked can "
                           "collect this approval"}
    t["status"] = "paid"
    _save(tickets)
    why = f"{t['reason']} (approved by {t['approved_by']})"
    return store.pay_refund(t["order_id"], t["amount"], why,
                            tool_context.user_id,
                            tool_context.session.id)


TOOLS = [id_tools.get_order, id_tools.refund,
         LongRunningFunctionTool(ask_manager), pay_approved]
INSTRUCTION = """\
You help staff with refunds. Use refund for amounts within
the staff limit. If refund is blocked as over the limit,
call ask_manager once and tell the staff member the ticket.
When a manager's decision arrives, act on it: if approved,
call pay_approved with the ticket. Be brief."""
