"""Lena is a human. She writes into the conversation, and later the agent goes on. Does it know what she has said?"""

import asyncio

from google.adk.events import Event, EventActions
from google.adk.sessions import InMemorySessionService
from google.genai import types

from agents.case_desk.agent import root_agent
from scripts.helper import Chat


async def main():
    chat = Chat(root_agent, InMemorySessionService())
    for sentence in ("I am Ana. The zip of my jacket is broken, order 1042.", "I want a new one, but in size L, please."):
        print("Ana:  ", sentence)
        print("agent:", (await chat.say(sentence)).text)

    text = "Hello Ana, this is Lena from the shop. Size L comes in on Thursday. I have put one aside for you."
    await chat.sessions.append_event(await chat.session(), Event(
        author="Lena", invocation_id="by-hand", content=types.Content(role="model", parts=[types.Part(text=text)]),
        actions=EventActions(state_delta={"helper": "Lena"})))
    print("Lena: ", text)

    print("Ana:   Great! Sorry, when does it come in?")
    print("agent:", (await chat.say("Great! Sorry, when does it come in?")).text)


if __name__ == "__main__":
    asyncio.run(main())
