"""What does a summary look like, and what happens to the old pages? Five questions, and then we open the folder."""

import asyncio
import sys

from google.adk.agents import Agent

from scripts.helper import Shop
from scripts.long_talk import WAYS
from scripts.summer import SUMMER


async def main():
    way = " ".join(sys.argv[1:]) or "summary"
    agent = Agent(name="diary", model="gemini-3.5-flash-lite", instruction="You are the garden helper of a small shop. Answer in one sentence.")
    shop = Shop(agent, **WAYS[way])
    for sentence in SUMMER[:5]:
        await shop.say("nora", "summer", sentence)
    for number, event in enumerate((await shop.session("nora", "summer")).events, 1):
        notes = event.actions.compaction
        text = notes.compacted_content.parts[0].text if notes else event.content.parts[0].text
        print(f"{number:>2} {'SUMMARY' if notes else event.author:<8} {text.strip() if notes else ' '.join(text.split())[:80]}")


if __name__ == "__main__":
    asyncio.run(main())
