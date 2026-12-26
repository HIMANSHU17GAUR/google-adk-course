"""An order with three steps. After a power failure, we can continue it."""

import asyncio
import sys

from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions import DatabaseSessionService
from google.genai import types

from agents.order_agent.agent import app

load_dotenv()
WHO = {"user_id": "anna", "session_id": "order-1"}


async def main(what: str):
    sessions = DatabaseSessionService("sqlite+aiosqlite:///orders.db")
    runner = Runner(app=app, session_service=sessions, auto_create_session=True)

    if what == "new":
        text = types.Part(text="I want to buy one lamp.")
        run = {"new_message": types.Content(role="user", parts=[text])}
    else:
        saved = await sessions.get_session(app_name=app.name, **WHO)
        run = {"invocation_id": saved.events[-1].invocation_id}
        print(len(saved.events), "events are saved. We continue the same run.")

    async for event in runner.run_async(**WHO, **run):
        if event.content and event.content.parts[0].text:
            print("The answer:", event.content.parts[0].text)


asyncio.run(main(sys.argv[1]))
