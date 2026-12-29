"""Lena moves to a new home. Three modes for the other agents: chat, task, single_turn."""

import asyncio

from google.adk.agents import Agent

from agents.comet.moving import MOVING, calendar, mover, speed
from agents.comet.team import SMALL
from agents.comet.tools import move_line
from scripts.helper import Talk, nice

desk = Agent(name="front_desk", model=SMALL, sub_agents=[mover, speed, calendar], tools=[move_line],
             instruction="You are the front desk of Comet, an internet company. " + MOVING)
LENA = ["Hello, we are moving in March!", "Graz, Sonnenweg 12", "The second floor", "On the 5th of March"]


async def main():
    talk = Talk(desk)
    for sentence in LENA:
        result = await talk.say(sentence)
        print(f"\nLena: {sentence}")
        for step in result.path:
            print(f"      {step}")
        print(nice(f"{result.who}: {result.text}"))
    print("\nWhat has come back?")
    for event in result.events:
        for answer in event.get_function_responses():
            if answer.name in ("mover", "speed", "calendar"):
                print(nice(f"   {answer.name}: {answer.response}"))


if __name__ == "__main__":
    asyncio.run(main())
