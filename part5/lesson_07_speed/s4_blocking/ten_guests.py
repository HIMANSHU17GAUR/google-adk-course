"""Guest 1 needs the slow partner. Nine others say hello."""

import asyncio
import time

import partner
from google.adk import Agent
from google.adk.runners import InMemoryRunner
from google.genai import types
from robot import Robot

HELLO = Robot(turns=[(0.5, 0, "Hello, how can I help?")])


def slow_desk(tool):
    call = [(tool.__name__, {"room": "garden-double"})]
    robot = Robot(turns=[(0.2, 0, call), (0.5, 0, "One is free")])
    return Agent(name="desk", model=robot, tools=[tool])


async def guest(agent, config=None):
    """One guest, one question: seconds until the answer."""
    start = time.perf_counter()
    runner = InMemoryRunner(agent=agent)
    chat = await runner.session_service.create_session(
        app_name=runner.app_name, user_id="guest"
    )
    async for _ in runner.run_async(
        user_id="guest",
        session_id=chat.id,
        new_message=types.UserContent("Hi!"),
        run_config=config,
    ):
        pass
    return time.perf_counter() - start


async def pulse(gaps):
    """Beats every 10 ms. A long gap: nobody was served."""
    last = time.perf_counter()
    while True:
        await asyncio.sleep(0.01)
        now = time.perf_counter()
        gaps.append(now - last)
        last = now


async def evening(tool):
    gaps = []
    heart = asyncio.create_task(pulse(gaps))
    others = [Agent(name="desk", model=HELLO) for _ in range(9)]
    first, *rest = await asyncio.gather(
        *(guest(agent) for agent in [slow_desk(tool), *others])
    )
    heart.cancel()
    return first, sorted(rest)[4], max(rest), max(gaps)


async def main():
    await guest(Agent(name="desk", model=HELLO))  # warm up
    print("stand-in model; seconds")
    print("the slow tool   guest 1   middle of 9   ", end="")
    print("slowest of 9   longest silence")
    tools = partner.blocks, partner.waits, partner.in_a_thread
    for tool in tools:
        one, middle, slowest, gap = await evening(tool)
        row = f"{one:>9.1f}{middle:>14.1f}{slowest:>15.1f}"
        print(f"{tool.__name__:<14}{row}{gap:>18.2f}")


if __name__ == "__main__":
    asyncio.run(main())
