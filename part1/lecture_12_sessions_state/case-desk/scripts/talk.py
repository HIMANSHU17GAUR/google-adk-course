"""One sentence, and then the program ends. talk.py memory ana "Where is my jacket?" """

import asyncio
import sys

from google.adk.errors import StaleSessionError

from agents.case_desk.agent import root_agent
from scripts.helper import APP, Chat
from scripts.storage import storage


async def main():
    place, user, sentence = sys.argv[1:4]
    sessions, number = storage(place), f"{user}-monday"
    old = await sessions.get_session(app_name=APP, user_id=user, session_id=number)
    if not old:
        await sessions.create_session(app_name=APP, user_id=user, session_id=number)
    print(f"{len(old.events) if old else 0} old events")
    try:
        print("agent:", (await Chat(root_agent, sessions, user, number).say(sentence)).text)
    except StaleSessionError as error:
        print("StaleSessionError:", str(error)[:90])


if __name__ == "__main__":
    asyncio.run(main())
