"""An address check costs 5 cents for each call. Three for each conversation, not more."""

import asyncio

from google.adk.agents import Agent
from google.adk.tools import ToolContext

from scripts.helper import ask

LIMIT = 3


def check_address(street: str, city: str, tool_context: ToolContext) -> dict:
    """Checks if an address exists. Costs money."""
    used = tool_context.state.get("address_checks", 0)
    if used >= LIMIT:
        return {"problem": "The limit for address checks is reached.",
                "help": "Do not try again. Ask the customer to write one complete address."}
    tool_context.state["address_checks"] = used + 1
    return {"exists": False, "street": street, "city": city}


agent = Agent(
    name="shop", model="gemini-3.5-flash-lite", tools=[check_address],
    instruction="Check every address that the customer gives you. Max 25 words.",
)

if __name__ == "__main__":
    result = asyncio.run(ask(
        agent, "Is it 7 Hill Street, 7 Hill Road, 7 Hill Lane, 7 Hill Way, or 7 Hill Park in Pune? "
               "Please check them all.", show=True))
    print(result.text)
