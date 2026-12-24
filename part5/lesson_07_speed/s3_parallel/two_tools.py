"""Two tools: one after another, or at the same time?"""

import asyncio
import time

import slow_tools as t
from google.adk import Agent
from google.adk.agents.run_config import (
    RunConfig,
    ToolThreadPoolConfig,
)
from google.adk.runners import InMemoryRunner
from google.genai import types
from robot import Robot

POOL = ToolThreadPoolConfig()  # 4 threads
THREADS = RunConfig(tool_thread_pool_config=POOL)
SAID = (1.2, 0.2, "Two rooms are free, and your dog is welcome.")


def desk(rooms, pets, together):
    """The robot asks for both tools in one turn, or in two."""
    a = (rooms.__name__, {"night": "2027-01-08"})
    b = (pets.__name__, {"hotel": "seaview"})
    if together:
        turns = [(1.3, 0, [a, b]), SAID]
    else:
        turns = [(1.3, 0, [a]), (1.3, 0, [b]), SAID]
    robot = Robot(turns=turns)
    return Agent(name="desk", model=robot, tools=[rooms, pets])


async def seconds(agent, config=None):
    runner = InMemoryRunner(agent=agent)
    chat = await runner.session_service.create_session(
        app_name=runner.app_name, user_id="guest"
    )
    start = time.perf_counter()
    async for _ in runner.run_async(
        user_id="guest",
        session_id=chat.id,
        new_message=types.UserContent("A room, and my dog?"),
        run_config=config,
    ):
        pass
    return time.perf_counter() - start


GOOD = (t.rooms_async, t.pets_async)
SYNC = (t.rooms_sync, t.pets_sync)
WRONG = (t.rooms_wrong, t.pets_wrong)
TESTS = [
    ("two turns", "async", GOOD, None),
    ("one turn", "async", GOOD, None),
    ("one turn", "normal def", SYNC, None),
    ("one turn", "async, but blocks", WRONG, None),
    ("one turn", "normal def + threads", SYNC, THREADS),
    ("one turn", "blocks + threads", WRONG, THREADS),
]


async def main():
    await seconds(desk(*GOOD, True))  # warm up, not counted
    print("stand-in model; each of the 2 tools waits 1 second")
    print("the model asks  the tools are           ", end="")
    print("model  tools  answer")
    for asks, kind, tools, config in TESTS:
        one = asks == "one turn"
        total = await seconds(desk(*tools, one), config)
        model = 2.7 if one else 4.0  # the waiting of the robot
        print(f"{asks:<16}{kind:<24}{model:>5.1f}", end="")
        print(f"{total - model:>7.1f}{total:>8.1f}")


if __name__ == "__main__":
    asyncio.run(main())
