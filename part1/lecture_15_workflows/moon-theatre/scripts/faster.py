"""Three offices, one second each. One after the other, or all at once?"""

import asyncio
import time

from google.adk import Workflow
from google.adk.workflow import JoinNode, node

from scripts.helper import Desk


def office(name: str):
    async def ask(node_input):
        await asyncio.sleep(1)                  # we wait for another computer
        return f"{name} is okay"
    return node(ask, name=name)


def report(node_input) -> str:
    return str(node_input)


light, sound, fire = office("light"), office("sound"), office("fire")
PLANS = {
    "one after the other": [("START", light, sound, fire, report)],
    "all at once": [("START", (light, sound, fire), JoinNode(name="together"), report)],
}


async def main():
    for title, edges in PLANS.items():
        start = time.perf_counter()
        result = await Desk(Workflow(name="evening", edges=edges)).send("Can we open the doors?")
        print(f"{title:<20} {time.perf_counter() - start:.1f} seconds   {result.steps[-1][1]}")


asyncio.run(main())
