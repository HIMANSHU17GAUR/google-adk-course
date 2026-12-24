"""Which chats hold the key? With a stand-in model, no cloud.

  python search.py
"""

import asyncio
import logging
import os
import sqlite3
from pathlib import Path

import pay as tools
from google.adk import Agent
from google.adk.models import BaseLlm, LlmResponse
from google.adk.runners import Runner
from google.adk.sessions.sqlite_session_service import (
    SqliteSessionService,
)
from google.genai import types

KEY = os.environ["PAY_KEY"] = "test-key-93f1c7"  # made up
seen = []  # everything that the model could read


class StandIn(BaseLlm):
    """Plays the model: calls the tool, then says thank you."""

    async def generate_content_async(self, request, stream=False):
        seen.append(str(request.contents))
        if request.contents[-1].parts[0].function_response:
            part = types.Part(text="Paid. Thank you.")
        else:
            [tool] = request.tools_dict
            part = types.Part.from_function_call(
                name=tool, args={"booking": 7, "rupees": 13000}
            )
        yield LlmResponse(
            content=types.Content(role="model", parts=[part])
        )


async def chat(tool, file):
    """One guest pays. The chat is saved in the file."""
    chats = SqliteSessionService(str(file))
    desk = Agent(
        name="desk", model=StandIn(model="stand-in"), tools=[tool]
    )
    runner = Runner(
        app_name="desk", agent=desk, session_service=chats
    )
    names = {"user_id": "asha", "session_id": "1"}
    await chats.create_session(app_name="desk", **names)
    async for _ in runner.run_async(
        **names, new_message=types.UserContent("Please pay")
    ):
        pass


def rows_with_the_key(file):
    """Looks at every row of every table."""
    db = sqlite3.connect(file)
    tables = db.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table'"
    ).fetchall()
    rows = [
        row
        for (table,) in tables
        for row in db.execute(f"SELECT * FROM {table}")
    ]
    db.close()
    return sum(KEY in str(row) for row in rows)


async def main():
    for tool in (tools.pay_careless, tools.pay):
        seen.clear()
        file = Path(f"{tool.__name__}.db")
        file.unlink(missing_ok=True)
        await chat(tool, file)
        saw = any(KEY in text for text in seen)
        print(
            f"{tool.__name__:<13} the model saw the key: {saw!s:<6}"
            f" chat database: {rows_with_the_key(file)}"
            " rows with the key"
        )


if __name__ == "__main__":
    # A stand-in does not count tokens. ADK would warn us about it.
    logging.getLogger("google_adk").setLevel(logging.ERROR)
    asyncio.run(main())
