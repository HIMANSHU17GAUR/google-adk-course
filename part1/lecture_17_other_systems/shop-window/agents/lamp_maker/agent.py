"""An agent that helps you to make your own lamp. It can use the web page itself."""

from ag_ui_adk import AGUIToolset
from google.adk import Agent
from google.adk.tools import ToolContext

PRICES = {"small": 39, "medium": 59, "large": 89}


def price(size: str, tool_context: ToolContext) -> dict:
    """What does a lamp cost? The size is small, medium, or large."""
    euros = PRICES.get(size, PRICES["medium"])
    tool_context.state["price"] = euros                # the page sees this at once
    return {"size": size, "euros": euros}


root_agent = Agent(
    name="lamp_maker",
    model="gemini-3.5-flash-lite",
    instruction="""You help a customer to make their own lamp. Answer in one or two short sentences.
    If the customer talks about how the lamp looks, show it on the page with show_lamp. Always look up the price, too.""",
    tools=[price, AGUIToolset()],                      # the tools of the page come with each request
)
