"""Ana changes her wish. Two tools do the same. Is it saved, in memory and in a file?"""

import asyncio
from pathlib import Path

from google.adk.agents import Agent
from google.adk.tools import ToolContext

from scripts.helper import Chat
from scripts.storage import storage


def change_wish(wish: str, tool_context: ToolContext) -> str:
    """Changes the wish of the open case."""
    tool_context.state["case"]["wish"] = wish                               # only inside of the case
    return "saved"


def change_wish_well(wish: str, tool_context: ToolContext) -> str:
    """Changes the wish of the open case."""
    tool_context.state["case"] = {**tool_context.state["case"], "wish": wish}      # a new case for the state
    return "saved"


async def main():
    for tool in (change_wish, change_wish_well):
        agent = Agent(name="desk", model="gemini-3.5-flash-lite", tools=[tool],
                      instruction="Change the wish if the customer asks. Answer in one short sentence. The case: {case}")
        for place in ("memory", "file"):
            Path("inner.db").unlink(missing_ok=True)
            chat = Chat(agent, storage(place, "inner.db"))
            answer = await chat.say("I want a repair, please.", state={"case": {"id": "C-1042", "wish": "exchange"}})
            print(f"{tool.__name__:<17} {place:<7} {(await chat.session()).state['case']['wish']:<9} agent: {answer.text[:60]}")


if __name__ == "__main__":
    asyncio.run(main())
