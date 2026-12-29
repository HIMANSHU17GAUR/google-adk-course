"""One customer clicks twice. Two requests for the same conversation, at the same time."""

import asyncio
import sys
from pathlib import Path

from google.adk.errors import StaleSessionError

from agents.case_desk.agent import root_agent
from scripts.helper import Chat, what
from scripts.storage import storage

LOCKS: dict[str, asyncio.Lock] = {}


async def send(chat, sentence, lock):
    try:
        if not lock:
            return (await chat.say(sentence)).text
        async with LOCKS.setdefault(chat.id, asyncio.Lock()):      # one after the other, for each conversation
            return (await chat.say(sentence)).text
    except StaleSessionError as error:
        return f"{type(error).__name__}: {error}"


async def main():
    place, lock = sys.argv[1], "--lock" in sys.argv
    Path("double.db").unlink(missing_ok=True)                      # each test starts fresh
    chat = Chat(root_agent, storage(place, "double.db"))
    await chat.say("Hello, I am Ana. It is about order 1042, the zip is broken.")
    before = len((await chat.session()).events)
    click = "I want a new one. Please open the case."
    for number, answer in enumerate(await asyncio.gather(send(chat, click, lock), send(chat, click, lock)), 1):
        print(f"click {number}:", answer[:150])
    print()
    session = await chat.session()
    for event in session.events[before:]:
        print(f"  {event.invocation_id[-4:]}  {event.author:<10}", what(event)[:80])
    print("cases:", session.state.get("user:cases"))


if __name__ == "__main__":
    asyncio.run(main())
