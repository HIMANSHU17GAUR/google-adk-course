"""200 answers. Most are quick, but one in ten is slow."""

import asyncio
import random
import time

from google.adk import Agent
from google.adk.runners import InMemoryRunner
from google.genai import types
from percentiles import average, picture, summary
from robot import Robot

random.seed(7)  # the same evening again and again
GUESTS, AT_ONCE = 200, 50


def waiting(number):
    """Seconds of the robot, close to our real runs: a price
    needed 2.7, a question about the documents 7.8."""
    if number % 10 == 0:
        return random.uniform(7.0, 10.0)
    return random.uniform(2.3, 3.0)


async def one_guest(number, doors):
    robot = Robot(turns=[(waiting(number), 0, "Here you are.")])
    runner = InMemoryRunner(agent=Agent(name="desk", model=robot))
    async with doors:
        start = time.perf_counter()
        await runner.session_service.create_session(
            app_name=runner.app_name,
            user_id="guest",
            session_id="chat",
        )
        async for _ in runner.run_async(
            user_id="guest",
            session_id="chat",
            new_message=types.UserContent("A question"),
        ):
            pass
        return time.perf_counter() - start


async def main():
    doors = asyncio.Semaphore(AT_ONCE)
    times = await asyncio.gather(
        *(one_guest(n, doors) for n in range(GUESTS))
    )
    print(f"stand-in model, {GUESTS} answers")
    print("seconds  answers")
    picture(times)
    print(summary(times))
    middle = average(times)
    near = sum(abs(t - middle) < 0.1 for t in times)
    print(f"guests who waited {middle:.1f} seconds: {near}")


asyncio.run(main())
