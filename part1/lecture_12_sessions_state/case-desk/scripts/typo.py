"""A small typing mistake in a key. Without a list of the keys nobody notices it."""

import asyncio

from google.adk.agents import Agent
from google.adk.sessions import InMemorySessionService
from google.adk.tools import ToolContext
from pydantic import BaseModel

from scripts.helper import Chat


class CaseState(BaseModel):
    order: int | None = None
    wish: str | None = None


def save_wish(wish: str, tool_context: ToolContext) -> str:
    """Saves the wish of the customer: repair, exchange or money back."""
    tool_context.state["whish"] = wish           # there it is
    return "saved"


async def main():
    for title, more in (("without a list", {}), ("with a list", {"state_schema": CaseState})):
        agent = Agent(name="desk", model="gemini-3.5-flash-lite", tools=[save_wish],
                      instruction="Save the wish. Answer in one short sentence.", **more)
        chat = Chat(agent, InMemorySessionService())
        print(f"\n--- {title}")
        try:
            print("agent:", (await chat.say("I want my money back.")).text)
        except Exception as error:  # noqa: BLE001
            print(type(error).__name__, str(error)[:200])
        print("state:", (await chat.session()).state)


if __name__ == "__main__":
    asyncio.run(main())
