"""The list for later. What needs the mainland, waits here, and each line has its own number.
python -m scripts.later ask "..."   the small model writes it on the list
python -m scripts.later send        the cable is back (with CRASH=1, it breaks again after the first line)"""

import asyncio
import os
import sqlite3
import sys
import uuid

from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner

from common.models import house

island, mainland = sqlite3.connect("island.db"), sqlite3.connect("mainland.db")
island.execute("CREATE TABLE IF NOT EXISTS later (number TEXT PRIMARY KEY, wish TEXT, sent INT DEFAULT 0)")
mainland.execute("CREATE TABLE IF NOT EXISTS wishes (number TEXT PRIMARY KEY, wish TEXT)")


def later(wish: str) -> dict:
    """Writes a wish on the list for the mainland, for example 'refund for order A-1001'."""
    number = uuid.uuid4().hex[:8]  # the number is born here, before anything is sent
    with island:
        island.execute("INSERT INTO later (number, wish) VALUES (?, ?)", (number, wish))
    return {"on_the_list": number}


def receive(number, wish):  # this part lives on the mainland
    with mainland:
        new = mainland.execute("INSERT OR IGNORE INTO wishes VALUES (?, ?)", (number, wish)).rowcount
    return "thank you" if new else "I've already got this one"


def send():
    for number, wish in island.execute("SELECT number, wish FROM later WHERE sent = 0").fetchall():
        print(f"{number} {wish}: {receive(number, wish)}", flush=True)
        if os.getenv("CRASH"):
            sys.exit("--- the cable breaks again, before we can tick it off ---")
        with island:
            island.execute("UPDATE later SET sent = 1 WHERE number = ?", (number,))


async def ask(text):
    agent = Agent(
        name="island_desk",
        model=house(),
        instruction="""There's no line to the mainland. You can't refund or change anything yourself.
Write the wish on the list with your tool. Then tell the customer in one sentence that it's only on the list.""",
        tools=[later],
    )
    events = await InMemoryRunner(agent=agent, app_name="island").run_debug(text, quiet=True)
    print("agent:", "".join(p.text or "" for p in events[-1].content.parts if not p.thought).strip())


asyncio.run(ask(sys.argv[2])) if sys.argv[1] == "ask" else send()
