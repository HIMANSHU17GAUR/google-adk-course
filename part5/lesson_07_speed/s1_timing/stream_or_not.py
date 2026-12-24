"""What do live words change? The first word, not the last one."""

import asyncio

from google.adk import Agent
from google.adk.agents.run_config import StreamingMode
from google.adk.apps import App
from one_answer import ask
from robot import Robot
from timing import Timing

# Hello: real times of one run. Tips: our example, not measured.
QUESTIONS = {
    "Hello! (short answer)": (2.9, 0.5, "hello " * 20),
    "Ten tips for Goa (long)": (2.9, 8.0, "a tip " * 150),
}
MODES = {
    "all at once": StreamingMode.NONE,
    "live words": StreamingMode.SSE,
}


async def one(question, turn, way):
    desk = Agent(name="front_desk", model=Robot(turns=[turn]))
    timing = Timing()
    app = App(name="staydesk", root_agent=desk, plugins=[timing])
    await ask(app, question, MODES[way])
    word, end = timing.first_word, timing.total
    return f"{question:<26}{way:<14}{word:>10.1f}{end:>12.1f}"


async def main():
    print("stand-in model")
    print("question".ljust(40) + "first word   last word")
    jobs = [
        one(question, turn, way)
        for question, turn in QUESTIONS.items()
        for way in MODES
    ]
    for row in await asyncio.gather(*jobs):
        print(row)


asyncio.run(main())
