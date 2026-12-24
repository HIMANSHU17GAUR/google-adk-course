"""A partner that never answers. How long does the guest wait?"""

import asyncio
import time

import partner
from google.adk import Agent
from google.adk.runners import InMemoryRunner
from google.genai import types
from robot import Robot

PATIENCE = 10  # then our guest closes the page


async def guest(tool):
    """Seconds, and what the tool gave to the model."""
    call = [(tool.__name__, {"room": "a double"})]
    robot = Robot(turns=[(0.5, 0, call), (0.5, 0, "(answer)")])
    desk = Agent(name="desk", model=robot, tools=[tool])
    runner = InMemoryRunner(agent=desk)
    chat = await runner.session_service.create_session(
        app_name=runner.app_name, user_id="guest"
    )
    start, given = time.perf_counter(), None
    try:
        async with asyncio.timeout(PATIENCE):
            async for event in runner.run_async(
                user_id="guest",
                session_id=chat.id,
                new_message=types.UserContent("A room, please"),
            ):
                for answer in event.get_function_responses():
                    given = answer.response
    except TimeoutError:
        pass
    return time.perf_counter() - start, given


async def main():
    print("stand-in model; the guest leaves after 10 seconds")
    print("the tool            the guest   the model got")
    for tool in (
        partner.no_limit,
        partner.with_limit,
        partner.limit_but_blocks,
        partner.limit_and_thread,
    ):
        seconds, given = await guest(tool)
        print(f"{tool.__name__:<18}{seconds:>7.1f} s", end="   ")
        print(given or "nothing, and the guest has left")


if __name__ == "__main__":
    asyncio.run(main())
