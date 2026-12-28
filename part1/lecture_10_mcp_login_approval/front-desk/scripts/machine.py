"""A login without a person. The hotel uses its own name and its own secret."""

import asyncio

from google.adk.agents import Agent

from hotel.points import offers
from scripts.helper import ask, names

agent = Agent(name="front_desk", model="gemini-3.8-flash", tools=[offers],
              instruction="You help Leo at the front desk. One short sentence.")


async def main():
    result = await ask(agent, "Which offers does the bonus club have for us?")
    print("waiting:", names(result.waiting) or "nobody, no page opens")
    print("calls:  ", names(result.calls), result.answers)
    print("agent:  ", result.text.strip())


asyncio.run(main())
