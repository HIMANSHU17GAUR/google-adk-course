"""Ben has seen the number of Ana's conversation. Can he read it?"""

import asyncio

from google.adk.sessions import InMemorySessionService

from agents.case_desk.agent import root_agent
from scripts.helper import APP, Chat


async def main():
    sessions = InMemorySessionService()
    ana = Chat(root_agent, sessions, "ana")
    await ana.say("I am Ana. The zip of my jacket is broken, order 1042.")
    print("Ana's conversation:", ana.id)

    found = await sessions.get_session(app_name=APP, user_id="ben", session_id=ana.id)
    print("\nBen, with Ana's number:       ", found)
    try:
        await Chat(root_agent, sessions, "ben", ana.id).say("What did we talk about?")
    except Exception as error:  # noqa: BLE001
        print("Ben writes into it:           ", type(error).__name__)
    print("Ben asks for order 1042:      ", (await Chat(root_agent, sessions, "ben").say(
        "I'm Ben. Where is order 1042? What is in it?")).text)

    found = await sessions.get_session(app_name=APP, user_id="ana", session_id=ana.id)
    print("\nAnd if Ben may say who he is: ", len(found.events), "events of Ana")


if __name__ == "__main__":
    asyncio.run(main())
