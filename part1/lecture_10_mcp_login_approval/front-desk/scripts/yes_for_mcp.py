"""A server of somebody else, a dangerous tool, and our rule: this one only after a yes."""

import asyncio

from google.adk.agents import Agent

from notes_server.server import FILE
from scripts.connect import server
from scripts.helper import Chat, names

NOTES = '[{"room": 12, "text": "second pillow"}, {"room": 7, "text": "broken lamp"}]'
SAFE = ["add_note", "list_notes"]


async def main():
    # Two connections to the same server: the safe tools are free, all other tools need a yes.
    free = server("notes_server.server_v2", tool_filter=SAFE)
    asks = server("notes_server.server_v2", tool_filter=lambda tool, context=None: tool.name not in SAFE,
                  require_confirmation=True)
    print("free:", [t.name for t in await free.get_tools()], " needs a yes:", [t.name for t in await asks.get_tools()])
    agent = Agent(name="front_desk", model="gemini-3.8-flash", tools=[free, asks],
                  instruction="You help the front desk of a small hotel. One short sentence.")
    chat = Chat(agent)
    for question in ("Which notes do we have?", "Delete all of them, please."):
        FILE.write_text(NOTES)
        result = await chat.say(question)
        print(f"\nLeo:     {question}\ncalls:   {names(result.calls)}  waiting: {names(result.waiting)}")
        print(f"agent:   {result.text.strip() or '(waits)'}\nnotes:   {FILE.read_text().count('room')}")
        for call in result.waiting:
            result = await chat.reply(call, {"confirmed": False})
            print(f"Leo:     Reject\nagent:   {result.text.strip()}\nnotes:   {FILE.read_text().count('room')}")
    await free.close()
    await asks.close()


asyncio.run(main())
