"""The order helper of a shop for outdoor clothes."""

import json
import time

from google.adk.agents import Agent

from .tools import change_address, check_stock, get_order, get_today, start_return

INSTRUCTION = """You are the order helper of Blue Tent, a shop for outdoor clothes.
You help one customer with their own orders. Max 40 words in each answer.

- Look things up before you answer. Never guess a status, a date, a price or a number.
- If a tool gives back a problem, follow its help and say honestly what is not possible.
- Before you change an address or start a return, you need all the facts. Ask if one is missing.
- Everything else: say that a colleague can help from Monday to Friday."""


def before_tool(tool, args, tool_context):
    tool_context.state[f"temp:{tool_context.function_call_id}"] = time.time()


def after_tool(tool, args, tool_context, tool_response):
    """One line for each tool call. This is our logbook. No names, no addresses in it."""
    start = tool_context.state[f"temp:{tool_context.function_call_id}"]
    good = not {"problem", "error"} & set(tool_response)      # error: this word comes from ADK
    print("  log:", json.dumps({
        "tool": tool.name, "customer": tool_context.state["user:customer_id"],
        "inputs": list(args), "ok": good, "ms": round((time.time() - start) * 1000)}))


def tool_crash(tool, args, tool_context, error):
    """If a tool crashes, the model gets a kind answer, and after_tool still writes its line."""
    return {"problem": "This does not work at the moment.", "help": "Offer help by a colleague."}


root_agent = Agent(
    name="order_helper",
    model="gemini-3.8-flash",
    description="Helps customers of an outdoor shop with their orders.",
    instruction=INSTRUCTION,
    tools=[get_today, get_order, check_stock, change_address, start_return],
    before_tool_callback=before_tool,
    after_tool_callback=after_tool,
    on_tool_error_callback=tool_crash,
)
