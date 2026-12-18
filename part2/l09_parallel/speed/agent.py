"""Same three waits: blocking def vs async def."""
import asyncio
import time

from google.adk import Workflow
from google.adk.workflow import JoinNode


def slow_a(node_input: str):
    time.sleep(2)           # blocks the whole event loop
    return "a"


def slow_b(node_input: str):
    time.sleep(2)
    return "b"


def slow_c(node_input: str):
    time.sleep(2)
    return "c"


async def fast_a(node_input: str):
    await asyncio.sleep(2)  # lets the other branches run
    return "a"


async def fast_b(node_input: str):
    await asyncio.sleep(2)
    return "b"


async def fast_c(node_input: str):
    await asyncio.sleep(2)
    return "c"


blocking = Workflow(
    name="blocking",
    edges=[("START", (slow_a, slow_b, slow_c),
            JoinNode(name="join"))],
)

root_agent = Workflow(
    name="non_blocking",
    edges=[("START", (fast_a, fast_b, fast_c),
            JoinNode(name="join"))],
)
