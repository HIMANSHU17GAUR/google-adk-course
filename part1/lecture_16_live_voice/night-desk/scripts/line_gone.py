"""The line is gone, and the guest calls again. Does the desk still know the guest?"""

import asyncio

from google.adk.sessions import InMemorySessionService

from agents.night_desk.agent import root_agent
from scripts.phone import Phone, say


async def main():
    for title, second in ("a new session", "call_2"), ("the same session", "call_1"):
        print(f"--- {title}")
        sessions = InMemorySessionService()
        await Phone(root_agent, sessions=sessions, session_id="call_1").call(say("think"))
        print("        (the line is gone)")
        phone = Phone(root_agent, sessions=sessions, session_id=second)
        await phone.call(say("gone"))
        phone.save(f"gone_{second}")


if __name__ == "__main__":
    asyncio.run(main())
