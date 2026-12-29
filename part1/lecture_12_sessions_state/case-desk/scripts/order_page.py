"""The button "Help with this order". The page knows the order already, so the agent should know it, too."""

import asyncio

from google.adk.sessions import InMemorySessionService

from agents.case_desk.agent import root_agent
from scripts.helper import APP, Chat

QUESTION = "Hello, I am Mira. Where are my boots?"


async def main():
    sessions = InMemorySessionService()

    empty = await sessions.create_session(app_name=APP, user_id="mira")
    button = await sessions.create_session(app_name=APP, user_id="mira", state={"order": 1044, "page": "my orders"})

    for title, session in (("an empty chat", empty), ("the button", button)):
        chat = Chat(root_agent, sessions, "mira", session.id)
        print(f"{title:<14}", (await chat.say(QUESTION)).text)


if __name__ == "__main__":
    asyncio.run(main())
