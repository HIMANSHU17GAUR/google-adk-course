"""The same question and the same facts. One instruction is made for the eye, and one is made for the ear."""

import asyncio

from google.adk import Agent

from agents.night_desk.agent import LIVE_MODEL, root_agent
from scripts.phone import Phone, say

for_the_eye = Agent(
    name="night_desk", model=LIVE_MODEL, tools=root_agent.tools,
    instruction="You are the assistant of the Hotel Seagull. Give complete and detailed answers, as a list with all opening times.")


async def main():
    for title, agent in ("eye", for_the_eye), ("ear", root_agent):
        print(f"--- made for the {title}")
        phone = Phone(agent)
        await phone.call(say("tomorrow"))
        print(f"        The desk speaks for {sum(len(sound) for _, sound in phone.desk) / 24000:.0f} seconds.")
        phone.save(f"for_the_{title}")


if __name__ == "__main__":
    asyncio.run(main())
