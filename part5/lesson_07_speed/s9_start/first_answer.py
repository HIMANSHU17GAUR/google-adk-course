"""The program is started. Is it really ready?

python first_answer.py         ADK loads parts when needed
python first_answer.py early   we load everything at the start
"""

import asyncio
import sys
import time

if "early" in sys.argv:
    import program  # noqa: F401
from google.adk import Agent
from google.adk.runners import InMemoryRunner
from google.genai import types
from robot import Robot

HELLO = Robot(turns=[(0.5, 0, "Hello, how can I help?")])


async def answer(runner, chat):
    """Seconds for one answer. The robot itself needs 0.5."""
    start = time.perf_counter()
    await runner.session_service.create_session(
        app_name=runner.app_name, user_id="guest", session_id=chat
    )
    async for _ in runner.run_async(
        user_id="guest",
        session_id=chat,
        new_message=types.UserContent("Hi!"),
    ):
        pass
    return time.perf_counter() - start


async def main():
    desk = Agent(name="desk", model=HELLO)
    runner = InMemoryRunner(agent=desk)
    print("stand-in model, it always needs 0.50 seconds")
    before = len(sys.modules)
    for number in ("first", "second", "third"):
        took = await answer(runner, number)
        print(f"{number:<7}guest  {took:.2f} s")
    late = len(sys.modules) - before
    print(f"{late} modules were loaded while guests waited")


asyncio.run(main())
