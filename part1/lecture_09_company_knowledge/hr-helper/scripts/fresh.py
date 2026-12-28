"""A question about something new. Once from the memory of the model, and once with Google Search."""

import asyncio

from google.adk.agents import Agent
from google.adk.tools import google_search

from scripts.helper import ask

QUESTION = "Which version of the Python package google-adk is the newest one, and from which day is it?"


async def main():
    print(QUESTION)
    for name, tools in (("from memory", []), ("with Google Search", [google_search])):
        agent = Agent(name="news", model="gemini-3.8-flash", tools=tools,
                      instruction="Answer in one sentence.")
        print("\n" + name)
        for number in (1, 2, 3):
            result = await ask(agent, QUESTION)
            print(f"  {number}. {result.text.strip()[:104]}")


asyncio.run(main())
