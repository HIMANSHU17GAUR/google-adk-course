"""One question, asked twice, and the time of every step."""

import asyncio

from desk import ASKED, app
from google.adk.agents.run_config import RunConfig, StreamingMode
from google.adk.runners import InMemoryRunner
from google.genai import types
from timing import Timing


async def ask(app, question, mode=StreamingMode.SSE):
    """A new guest asks once. Returns the last words."""
    runner = InMemoryRunner(app=app)
    chat = await runner.session_service.create_session(
        app_name=app.name, user_id="guest"
    )
    said = ""
    async for event in runner.run_async(
        user_id="guest",
        session_id=chat.id,
        new_message=types.UserContent(question),
        run_config=RunConfig(streaming_mode=mode),
    ):
        text = event.content and event.content.parts[0].text
        if event.author == app.root_agent.name and text:
            said = text
    return said


async def main():
    timing = Timing()
    print("stand-in model, with the waiting times of a real run")
    await ask(app(timing), ASKED)  # warm up, not counted
    print("guest:   ", ASKED)
    print("staydesk:", await ask(app(timing), ASKED))
    timing.show()


if __name__ == "__main__":
    asyncio.run(main())
