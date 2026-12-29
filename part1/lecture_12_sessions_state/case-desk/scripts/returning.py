"""Ana comes back. A new conversation, but the agent knows the name and the open case."""

import asyncio

from google.adk.sessions import InMemorySessionService

from agents.case_desk.agent import root_agent
from scripts.helper import APP, Chat

VISITS = (
    ("Ana, on Monday", "ana", ("Hello!", "I am Ana. The zip of my jacket is broken, order 1042. I want a new one.")),
    ("Ana, on Friday", "ana", ("Hi, it's me again.",)),
    ("Ben, on Friday", "ben", ("Hi, it's me again.",)),
)


async def main():
    sessions = InMemorySessionService()
    for title, user, sentences in VISITS:
        print(f"\n--- {title}, a new conversation")
        print("known before:", await sessions.get_user_state(app_name=APP, user_id=user) or "nothing")
        chat = Chat(root_agent, sessions, user)
        for sentence in sentences:
            print("customer:", sentence)
            print("agent:   ", (await chat.say(sentence)).text)


if __name__ == "__main__":
    asyncio.run(main())
