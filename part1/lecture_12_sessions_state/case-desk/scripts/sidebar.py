"""The list on the left side of a chat page: all conversations of one customer, with a title."""

import asyncio
import textwrap
import time
from pathlib import Path

from google.adk.agents import Agent

from scripts.helper import APP, Chat
from scripts.storage import storage

agent = Agent(name="desk", model="gemini-3.5-flash-lite", instruction="You are the case desk of a shop. One short sentence.")
FIRST = ("The zip of my rain jacket is broken.", "How do I clean hiking boots?", "I need an invoice for my company.")


async def main():
    Path("sidebar.db").unlink(missing_ok=True)
    sessions = storage("file", "sidebar.db")
    for sentence in FIRST:
        await Chat(agent, sessions).say(sentence, state={"title": textwrap.shorten(sentence, 30, placeholder=" ...")})

    found = (await sessions.list_sessions(app_name=APP, user_id="ana")).sessions
    for session in sorted(found, key=lambda s: s.last_update_time, reverse=True):
        clock = time.strftime("%H:%M", time.localtime(session.last_update_time))
        print(f"{clock}  {session.state['title']:<30} {len(session.events)} events loaded")

    one = await sessions.get_session(app_name=APP, user_id="ana", session_id=found[0].id)
    print("\nAna clicks on one of them:", len(one.events), "events loaded")


if __name__ == "__main__":
    asyncio.run(main())
