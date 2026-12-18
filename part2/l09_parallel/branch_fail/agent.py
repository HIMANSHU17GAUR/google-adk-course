"""One parallel branch fails. What happens to the others?"""
import asyncio

from google.adk import Event, Workflow
from google.adk.workflow import JoinNode


async def fast_ok(node_input: str):
    await asyncio.sleep(0.5)
    return "fast branch done"


async def slow_ok(node_input: str):
    await asyncio.sleep(3)
    print("slow branch finished")      # do we ever see this?
    return "slow branch done"


async def broken(node_input: str):
    await asyncio.sleep(1)
    raise ConnectionError("partner API is down")


def report(node_input: dict):
    return Event(message=str(node_input))


root_agent = Workflow(
    name="branch_fail",
    edges=[("START", (fast_ok, slow_ok, broken),
            JoinNode(name="join"), report)],
)
