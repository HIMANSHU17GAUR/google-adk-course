"""The tools of Comet. The customer comes from the login, never from the model."""

from google.adk.tools import ToolContext

from .data import CUSTOMERS, INVOICES, LINES, PLANS


def _me(tool_context: ToolContext) -> str:
    return tool_context.state.get("customer", "C-1001")


# billing
def my_invoices(tool_context: ToolContext) -> list[dict]:
    """The last invoices of the customer."""
    return INVOICES[_me(tool_context)]


def pay_back(invoice: str, reason: str, tool_context: ToolContext) -> dict:
    """Pays one invoice back to the customer."""
    tool_context.state["paid_back"] = tool_context.state.get("paid_back", []) + [invoice]
    return {"invoice": invoice, "status": "the money is on its way"}


# technical help
def check_line(tool_context: ToolContext) -> dict:
    """Measures the internet line of the customer, from the cable in the street to the router."""
    return LINES[_me(tool_context)]


def restart_router(tool_context: ToolContext) -> dict:
    """Restarts the router of the customer. The internet is off for two minutes."""
    return {"router": "restarted"}


def send_technician(day: str, tool_context: ToolContext) -> dict:
    """Sends a technician to the customer."""
    return {"technician": "comes", "day": day, "time": "between 9 and 12"}


# contracts and moving
def list_plans() -> dict:
    """All internet plans with their price for one month in euros."""
    return PLANS


def change_plan(plan: str, tool_context: ToolContext) -> dict:
    """Changes the plan of the customer from the next month on."""
    return {"plan": plan, "from": "1st of next month"} if plan in PLANS else {"error": f"we only have {list(PLANS)}"}


def move_line(new_address: str, day: str, tool_context: ToolContext) -> dict:
    """Moves the internet line of the customer to a new address."""
    return {"new_address": new_address, "day": day, "status": "planned"}


# login
def new_password(tool_context: ToolContext) -> dict:
    """Sends a link for a new password to the phone number that we know."""
    return {"sent_to": f"the phone number that ends with {CUSTOMERS[_me(tool_context)]['phone_ending']}"}


BILLING = [my_invoices, pay_back]
TECHNICAL = [check_line, restart_router, send_technician]
CONTRACTS = [list_plans, change_plan, move_line]
LOGIN = [new_password]
