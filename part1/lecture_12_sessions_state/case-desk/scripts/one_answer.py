"""State that lives for one answer only: temp. A callback looks up the customer, a tool uses it, and then it is gone."""

import asyncio

from google.adk.agents import Agent
from google.adk.agents.callback_context import CallbackContext
from google.adk.sessions import InMemorySessionService
from google.adk.tools import ToolContext

from scripts.helper import Chat

CUSTOMERS = {"ana": {"city": "Porto", "since": 2019, "email": "ana@example.com"}}


async def look_up(callback_context: CallbackContext):
    callback_context.state["temp:customer"] = CUSTOMERS[callback_context.user_id]      # from the customer system
    print("   before the answer: temp:customer is filled")


def shipping_days(tool_context: ToolContext) -> str:
    """Says how long a parcel takes to this customer."""
    city = tool_context.state["temp:customer"]["city"]
    print("   in the tool:       the city is", city)
    return f"3 days to {city}"


async def main():
    agent = Agent(name="desk", model="gemini-3.8-flash", tools=[shipping_days], before_agent_callback=look_up,
                  instruction="Answer in one short sentence.")
    chat = Chat(agent, InMemorySessionService())
    print("Ana:   How long does a parcel take to me?")
    print("agent:", (await chat.say("How long does a parcel take to me?")).text)
    print("saved in the session:", (await chat.session()).state or "nothing")


if __name__ == "__main__":
    asyncio.run(main())
