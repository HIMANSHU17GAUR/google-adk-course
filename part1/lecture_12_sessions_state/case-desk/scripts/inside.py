"""One conversation, and then we open the session and look inside."""

import asyncio

from google.adk.sessions import InMemorySessionService

from agents.case_desk.agent import root_agent
from scripts.helper import Chat, what


async def main():
    chat = Chat(root_agent, InMemorySessionService(), user="ana")
    for sentence in ("Hello, I am Ana. The zip of my jacket is broken. Order 1042.", "I'd like a new one, please."):
        print("Ana:  ", sentence)
        print("agent:", (await chat.say(sentence)).text)
    session = await chat.session()
    print(f"\napp: {session.app_name}   user: {session.user_id}   id: {session.id}\n")
    for number, event in enumerate(session.events, 1):
        print(f"{number:>2}. {event.author:<10}", what(event)[:90])
        if event.actions.state_delta:
            print(" " * 14, "changes:", event.actions.state_delta)
    print("\nthe state now:")
    for key, value in session.state.items():
        print("  ", key, "=", value)


if __name__ == "__main__":
    asyncio.run(main())
