"""We stand next to the cabinet and listen. What does the runner want from it, and when?"""

import asyncio

from google.adk.sessions import InMemorySessionService

from agents.case_desk.agent import root_agent
from scripts.helper import Chat, what


class Loud(InMemorySessionService):
    """The normal cabinet, but it tells us everything."""

    async def create_session(self, **wish):
        print("  a new folder for", wish["user_id"])
        return await super().create_session(**wish)

    async def get_session(self, **wish):
        session = await super().get_session(**wish)
        print("  give me the folder:", len(session.events), "pages")
        return session

    async def append_event(self, session, event):
        print("  a new page:", event.author.ljust(10), what(event)[:60], "| note:", list(event.actions.state_delta) or "-")
        return await super().append_event(session, event)


async def main():
    chat = Chat(root_agent, Loud())
    for sentence in ("I am Ana. Where is order 1042?", "Thank you!"):
        print("Ana:", sentence)
        await chat.say(sentence)


if __name__ == "__main__":
    asyncio.run(main())
