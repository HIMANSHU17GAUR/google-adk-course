"""The data and the tools of Blue Basket, an invented online shop. All tools only read."""

from google.adk.tools import ToolContext

SERVICES = {
    "payments": {"state": "slow", "errors_percent": 7.4, "last_release": "18 minutes ago"},
    "orders": {"state": "healthy", "errors_percent": 0.1, "last_release": "3 days ago"},
}
ORDERS = {
    "A-1001": {"thing": "coffee grinder", "status": "on its way", "arrives": "Thursday"},
    "A-1002": {"thing": "blue raincoat", "status": "being packed", "arrives": "Saturday"},
}
RULES = {
    "leave": "28 days of holiday leave in a year. Ask your manager two weeks before. For parental leave, ask Mia.",
    "travel": "Second class by train. A hotel up to 140 euros for one night.",
    "remote": "Up to three days a week from home. Tuesday is the day in the office.",
}
INVOICES = {
    "R-77": {"from": "Paper & Co", "ordered": 480.0, "invoice": 480.0},
    "R-78": {"from": "Bright Bulbs", "ordered": 1200.0, "invoice": 1290.0},
}


def service_health(service: str) -> dict:
    """Shows the state of one service of the shop, for example 'payments'."""
    return SERVICES.get(service.strip().lower()) or {"error": f"I know only {list(SERVICES)}."}


def find_order(number: str) -> dict:
    """Finds an order of a customer. The number looks like A-1001."""
    return ORDERS.get(number.strip().upper()) or {"error": f"There is no order {number}."}


def read_rule(topic: str) -> dict:
    """Reads the rules for the employees. Topics: leave (also parental), travel (also hotels), remote."""
    found = {word: text for word, text in RULES.items() if word in topic.lower()}
    return found or {"error": f"There are only rules for: {', '.join(RULES)}."}


def check_invoice(number: str, tool_context: ToolContext) -> dict:
    """Compares an invoice with the order. The number looks like R-77. Only for the finance team."""
    if tool_context.state.get("user:team") != "finance":  # the team comes from the login
        return {"error": "Only the finance team may see invoices."}
    invoice = INVOICES.get(number.strip().upper())
    if not invoice:
        return {"error": f"There is no invoice {number}."}
    return invoice | {"difference": invoice["invoice"] - invoice["ordered"]}
