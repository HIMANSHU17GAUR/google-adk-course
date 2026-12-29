"""Ana calls: "A repair? I have never said that!" We read the diary, and we look for the person who has changed it."""

import asyncio
from datetime import datetime

from google.adk.events import Event, EventActions
from google.adk.sessions import InMemorySessionService

from agents.case_desk.agent import root_agent
from scripts.helper import Chat, what


def history(session, key: str):
    """Who has changed this fact, when, and after which sentence?"""
    sentence = ""
    for event in session.events:
        if event.author == "user":
            sentence = what(event).removeprefix("says ")
        if key in event.actions.state_delta:
            yield event, event.actions.state_delta[key], sentence


async def main():
    chat = Chat(root_agent, InMemorySessionService())
    await chat.say("I am Ana, order 1042. The zip is broken. I want my money back.")
    await chat.say("Hm, wait. A new jacket is okay, too. Please change the case.")

    session = await chat.session()
    await chat.sessions.append_event(session, Event(author="workshop", actions=EventActions(
        state_delta={"case": {**session.state["case"], "wish": "repair"}})))

    session = await chat.session()
    print("In the case, there is:", session.state["case"]["wish"], "\n")
    for event, case, sentence in history(session, "case"):
        print(f"{datetime.fromtimestamp(event.timestamp):%H:%M:%S}  {event.author:<10} {case['wish']:<11} after: {sentence}")


if __name__ == "__main__":
    asyncio.run(main())
