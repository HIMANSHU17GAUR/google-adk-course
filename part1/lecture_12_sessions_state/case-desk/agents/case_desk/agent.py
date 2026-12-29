"""The case desk of Blue Tent, a small shop for outdoor clothes."""

import json
from datetime import date
from pathlib import Path

from google.adk.agents import Agent
from google.adk.tools import ToolContext

ORDERS = json.loads((Path(__file__).parents[2] / "data" / "orders.json").read_text())


def find_order(number: int, tool_context: ToolContext) -> dict:
    """Looks up an order of this customer."""
    order = ORDERS.get(str(number))
    if not order or order["customer"] != tool_context.user_id:
        return {"error": f"This customer has no order {number}. Ask for the number on the invoice."}
    tool_context.state["order"] = number                # this conversation is about this order
    return order


def remember_name(name: str, tool_context: ToolContext) -> str:
    """Saves how the customer wants to be called."""
    tool_context.state["user:name"] = name              # for all conversations of this customer
    return "saved"


def open_case(problem: str, wish: str, tool_context: ToolContext) -> dict:
    """Opens a case for our people. The wish is repair, exchange or money back."""
    number = tool_context.state.get("order")
    if not number:
        return {"error": "Look up the order first."}
    case = {"id": f"C-{number}", "order": number, "problem": problem, "wish": wish, "opened": str(date.today())}
    tool_context.state["case"] = case
    tool_context.state["user:cases"] = [*tool_context.state.get("user:cases", []), case["id"]]
    return case


INSTRUCTION = """You are the case desk of Blue Tent, a small shop for outdoor clothes. Answer in one or two short sentences.
The name of the customer: {user:name?}
If the name is empty, ask for it once, in a friendly way. If you know it, use it in your first sentence.
Open cases of this customer: {user:cases?}
The order of this conversation: {order?}
Look up an order before you say anything about it. Before you open a case, you need the problem and the wish."""

root_agent = Agent(name="case_desk", model="gemini-3.8-flash", instruction=INSTRUCTION,
                   tools=[find_order, remember_name, open_case])
