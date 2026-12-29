"""A poster on the wall: the shop is closed. Later we take it down. Do all customers hear it?"""

import asyncio

from google.adk.agents import Agent
from google.adk.events import Event, EventActions
from google.adk.sessions import InMemorySessionService

from scripts.helper import APP, Chat

PLAIN = """You are the case desk of the shop Blue Tent. Answer in one short sentence.
We are open from Monday to Saturday, 9 to 18. Notice of today: {app:notice?}"""
CLEAR = PLAIN + """
The notice can change during a conversation. What you read here is always right, also if you have said something else before."""
POSTERS = (("no poster", "", False), ("closed", "Closed on Wednesday, 6 January.", True), ("taken down", "", False),
           ("open as usual", "Open on Wednesday, 6 January, as usual.", False))


async def ask(chat, closed: bool) -> bool:
    answer = (await chat.say("Can I come on Wednesday, 6 January?")).text
    return ("closed" in answer.lower()) == closed


async def main():
    print(f"{'':<20}" + "".join(f"{title:<16}" for title, _, _ in POSTERS))
    for title, instruction in (("the old letters", PLAIN), ("one more sentence", CLEAR)):
        sessions, agent = InMemorySessionService(), Agent(name="desk", model="gemini-3.8-flash", instruction=instruction)
        chats = [Chat(agent, sessions, f"customer-{number}") for number in range(10)]
        office = await sessions.create_session(app_name=APP, user_id="office")
        line = ""
        for _, text, closed in POSTERS:
            await sessions.append_event(office, Event(author="office", actions=EventActions(state_delta={"app:notice": text})))
            line += f"{sum(await asyncio.gather(*(ask(chat, closed) for chat in chats))):>2} of 10 right  "
        print(f"{title:<20}{line}")


if __name__ == "__main__":
    asyncio.run(main())
