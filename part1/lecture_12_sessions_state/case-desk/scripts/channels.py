"""Web page, mail and a group chat. Which message belongs to which conversation? You choose the ID yourself."""

import asyncio

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.runners import Runner
from google.adk.sessions.sqlite_session_service import SqliteSessionService
from google.genai import types

from scripts import helper  # noqa: F401  (a quiet terminal)

agent = Agent(name="desk", model="gemini-3.8-flash",
              instruction="You help a shop. Answer in one short sentence. You do not know something? Then say it, never guess.")
runner = Runner(app=App(name="channels", root_agent=agent), session_service=SqliteSessionService("channels.db"),
                auto_create_session=True)

MESSAGES = (  # who owns the conversation, which conversation, what somebody writes
    ("ana", "mail-c-1042", "The zip of my jacket is broken."),
    ("team-shop", "chat-thread-7", "Tom: Who has the key to the storeroom? I need it at 4."),
    ("team-shop", "chat-thread-7", "Lena: I have it. I am here until 5."),
    ("ana", "mail-c-1042", "Hello again. What was broken?"),
    ("team-shop", "chat-thread-7", "Tom: Who has the key, and until when is this person here?"),
    ("team-shop", "chat-thread-8", "Tom: Who has the key?"),
)


async def main():
    for owner, conversation, text in MESSAGES:
        print(f"{conversation:<14} {text}")
        async for event in runner.run_async(user_id=owner, session_id=conversation, new_message=types.UserContent(text)):
            if event.is_final_response():
                print(f"{'':<14} -> {event.content.parts[-1].text.strip()}")


if __name__ == "__main__":
    asyncio.run(main())
