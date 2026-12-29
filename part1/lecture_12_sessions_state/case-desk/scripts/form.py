"""A form with five fields, filled in a conversation. Mira stops in the middle, and goes on after a restart."""

import asyncio
from pathlib import Path

from google.adk.agents import Agent
from google.adk.agents.readonly_context import ReadonlyContext
from google.adk.tools import ToolContext

from scripts.helper import Chat
from scripts.storage import storage

FIELDS = ("order", "problem", "since when", "city", "phone")


def fill(field: str, value: str, tool_context: ToolContext) -> dict:
    """Writes one field of the form."""
    if field not in FIELDS:
        return {"error": f"Only these fields: {', '.join(FIELDS)}"}
    tool_context.state["form"] = {**tool_context.state.get("form", {}), field: value}
    return {"still missing": [f for f in FIELDS if f not in tool_context.state["form"]]}


def instruction(context: ReadonlyContext) -> str:
    form = context.state.get("form", {})
    missing = [field for field in FIELDS if field not in form]
    return (f"You help with the warranty form of Blue Tent. Already filled: {form or 'nothing'}. "
            f"Still missing: {', '.join(missing) or 'nothing, say thank you'}. "
            "Save everything that the customer says. Then ask for the next missing field, only one. Short sentences.")


agent = Agent(name="form", model="gemini-3.8-flash", tools=[fill], instruction=instruction)


async def main():
    Path("form.db").unlink(missing_ok=True)
    number = None
    for sentences in (("Hello, the sole of my boots has come off. Order 1044.", "Since last weekend."),
                      ("Sorry, my train came. Where were we?", "Pune, and my number is 555 0123.")):
        chat = Chat(agent, storage("file", "form.db"), "mira", number)         # a fresh start each time
        for sentence in sentences:
            print("Mira: ", sentence)
            print("agent:", (await chat.say(sentence)).text)
        number = chat.id
        print("   the form:", (await chat.session()).state["form"], "\n")


if __name__ == "__main__":
    asyncio.run(main())
