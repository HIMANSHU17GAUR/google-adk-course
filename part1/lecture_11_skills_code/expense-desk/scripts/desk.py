"""Sam comes back from Vienna: photos of the receipts go in, a claim comes out. But only after a yes."""

import asyncio
import sys
from pathlib import Path

from google.genai import types

from agents.expense_desk.agent import root_agent
from scripts.helper import Chat, short


async def main(folder: str):
    photos = [types.Part.from_bytes(data=file.read_bytes(), mime_type="image/png")
              for file in sorted(Path(folder).glob("*.png"))]
    chat = Chat(root_agent)
    print(len(photos), "photos go to the agent")
    while (text := input("\nyou:   ")) != "bye":
        result = await chat.say(text, *photos)
        photos = []                                     # only with the first message
        while True:
            for call in result.calls:
                print("  ->", short(call)[:100])
            if result.text:
                print("agent:", result.text.strip())
            if not result.waiting:
                break
            question = result.waiting[0].args["toolConfirmation"]["hint"]
            yes = input(f"\n{question}\nyes or no? ") == "yes"
            result = await chat.reply(result.waiting[0], {"confirmed": yes})


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
