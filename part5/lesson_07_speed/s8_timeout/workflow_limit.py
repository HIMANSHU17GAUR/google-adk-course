"""A step of a workflow has its own limit in ADK: timeout."""

import asyncio
import logging
import time

from google.adk import Agent, Workflow
from google.adk.apps import App
from google.adk.plugins import BasePlugin
from google.adk.runners import InMemoryRunner
from google.adk.workflow import node
from robot import Robot

logging.getLogger("google_adk").setLevel(logging.CRITICAL)


async def look_up(node_input: str):
    """The search hangs today."""
    await asyncio.sleep(3600)


answering = Workflow(
    name="answering",
    description="Answers questions about the hotel.",
    input_schema=str,
    edges=[("START", node(look_up, timeout=2))],
)


class Honest(BasePlugin):
    """An error of a tool becomes an answer for the model."""

    async def on_tool_error_callback(self, *, error, **_):
        return {"error": f"{type(error).__name__}: say sorry"}


async def guest(*plugins):
    call = [("answering", {"request": "Pets?"})]
    robot = Robot(turns=[(0.5, 0, call), (0.5, 0, "(answer)")])
    desk = Agent(name="desk", model=robot, tools=[answering])
    app = App(name="desk", root_agent=desk, plugins=list(plugins))
    start, given = time.perf_counter(), None
    try:
        for event in await InMemoryRunner(app=app).run_debug(
            "Can I bring my dog?", quiet=True
        ):
            for answer in event.get_function_responses():
                given = answer.response
    except Exception as error:
        given = f"crash: {type(error).__name__}"
    print(f"{time.perf_counter() - start:4.1f} s   {given}")


async def main():
    print("stand-in model; node(look_up, timeout=2)")
    await guest()
    print("the same, with a plugin that catches errors of tools")
    await guest(Honest(name="honest"))


asyncio.run(main())
