"""Sends a message with a card number and an email."""
import asyncio

from google.adk.apps import App
from google.adk.runners import InMemoryRunner
from google.genai import types

from redact_plugin import RedactPlugin
from refund_desk.agent import root_agent

app = App(name="desk", root_agent=root_agent,
          plugins=[RedactPlugin()])
TEXT = ("I paid with card 4111 1111 1111 1234, mail me at "
        "asha.rao@example.com about refund for A-1001")


async def main():
    r = InMemoryRunner(app=app)
    s = await r.session_service.create_session(
        app_name="desk", user_id="asha")
    msg = types.Content(role="user",
                        parts=[types.Part(text=TEXT)])
    print("USER WROTE:", TEXT)
    async for e in r.run_async(
            user_id="asha", session_id=s.id, new_message=msg):
        pass


asyncio.run(main())
