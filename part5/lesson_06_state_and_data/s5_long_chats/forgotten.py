"""The guest says it once. Is it still there in turn 30?

python forgotten.py
"""

import asyncio

from google.adk import Agent, Runner
from google.adk.apps import App
from google.adk.plugins.context_filter_plugin import (
    ContextFilterPlugin,
)
from google.adk.sessions import InMemorySessionService
from google.adk.tools import ToolContext
from google.genai import types

from robot import Robot, calls, says

NOTE = " Allergies of this guest: {user:allergy?}"


def remember(allergy: str, tool_context: ToolContext) -> dict:
    """Keeps an allergy for all chats of this guest."""
    tool_context.state["user:allergy"] = allergy
    return {"saved": True}


class Reader(Robot):
    """Is the word peanuts anywhere in what the model gets?"""

    found: list = []

    async def generate_content_async(self, request, stream=False):
        chat = str(request.contents)
        rules = str(request.config.system_instruction)
        self.found = ["peanuts" in chat, "peanuts" in rules]
        last = request.contents[-1].parts[-1].text or ""
        if (
            "allergic" in last
            and "remember" in request.tools_dict
        ):
            yield calls("remember", allergy="peanuts")
        else:
            yield says("Of course.")


async def talk(plugins, note):
    model = Reader()
    desk = Agent(
        name="front_desk",
        model=model,
        instruction="You are StayDesk." + (NOTE if note else ""),
        tools=[remember] if note else [],
    )
    runner = Runner(
        app=App(
            name="staydesk", root_agent=desk, plugins=plugins
        ),
        session_service=InMemorySessionService(),
        auto_create_session=True,
    )
    lines = ["I am allergic to peanuts."] + [
        "And breakfast?"
    ] * 29
    for line in lines:
        words = types.Content(
            role="user", parts=[types.Part(text=line)]
        )
        async for _ in runner.run_async(
            user_id="asha", session_id="chat-1", new_message=words
        ):
            pass
    return model.found


async def main():
    keep_10 = ContextFilterPlugin(num_invocations_to_keep=10)
    print('Turn 30: does the stand-in model still get "peanuts"?')
    print(f"{'way':24}in the chat   in the instruction")
    for name, plugins, note in (
        ("send everything", [], False),
        ("filter: 10 turns", [keep_10], False),
        ("filter + note in state", [keep_10], True),
    ):
        chat, rules = await talk(plugins, note)
        print(f"{name:24}{str(chat):14}{rules}")


asyncio.run(main())
