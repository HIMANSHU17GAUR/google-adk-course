"""Ana has said the wrong thing. We go back to the moment before it."""

import asyncio

from google.adk.sessions import InMemorySessionService

from agents.case_desk.agent import root_agent
from scripts.helper import Chat


async def look(chat, title):
    session = await chat.session()
    print(f"\n--- {title}: {len(session.events)} events")
    for key in ("order", "case", "user:cases"):
        print(f"   {key:<12}", session.state.get(key, "-"))


async def main():
    chat = Chat(root_agent, InMemorySessionService())
    await chat.say("I am Ana. The zip of my jacket is broken, order 1042.")
    await look(chat, "before")
    wrong = await chat.say("I want my money back. Please open the case.")
    print("\nagent:", wrong.text)
    await look(chat, "after the wrong wish")

    await chat.runner.rewind_async(user_id=chat.user, session_id=chat.id,
                                   rewind_before_invocation_id=wrong.events[0].invocation_id)
    await look(chat, "after going back")
    print("\nagent:", (await chat.say("What was my last wish? Money back, or a new one?")).text)


if __name__ == "__main__":
    asyncio.run(main())
