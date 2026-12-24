"""The limit is reached. What does the guest see, and what does
the next message cost?

python friendly.py
"""

import asyncio

from google.adk import Agent
from google.adk.agents.invocation_context import (
    LlmCallsLimitExceededError,
)
from google.adk.agents.run_config import RunConfig
from google.adk.runners import InMemoryRunner
from loop import read_page
from robot import MORE, START, Looper

SORRY = "I cannot find this. I am asking a person for you."
LIMIT = RunConfig(max_llm_calls=15)


async def ask(runner, chat, text):
    """Never show an error of the program to a guest."""
    try:
        await runner.run_debug(
            text, session_id=chat, run_config=LIMIT, quiet=True
        )
    except LlmCallsLimitExceededError:
        return SORRY  # and here: open a ticket
    return "Done."


async def main():
    print("Stand-in model, max_llm_calls=15")
    model = Looper()
    desk = Agent(name="desk", model=model, tools=[read_page])
    runner = InMemoryRunner(agent=desk)
    print("guest     What is the price?")
    said = await ask(runner, "chat-1", "What is the price?")
    print("StayDesk ", said)
    chat = await runner.session_service.get_session(
        app_name=runner.app_name,
        user_id="debug_user_id",
        session_id="chat-1",
    )
    calls = sum(len(e.get_function_calls()) for e in chat.events)
    print(f"saved in the chat: {calls} tool calls and results")
    print("So the next message starts with about", end=" ")
    print(f"{START + MORE * calls:,} input tokens, not {START}.")


if __name__ == "__main__":
    asyncio.run(main())
