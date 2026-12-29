"""A supplier calls the office."""

import asyncio

from agents.office.agent import root_agent
from scripts.helper import Desk


async def main():
    desk = Desk(root_agent)
    for text in ("Hi, Jonas from Brightbox. When do we get our money?", "It's b-2201", "And B-2207?"):
        result = await desk.send(text)
        print("Jonas: ", text)
        for event in result.events:
            for call in event.get_function_calls():
                print("   tool:", call.name, dict(call.args))
        print("Office:", result.text)


asyncio.run(main())
