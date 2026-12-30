"""The invoice needs nine seconds. What does the guest hear in this time?"""

import asyncio
from typing import AsyncGenerator

from google.adk import Agent
from google.adk.tools import FunctionTool
from google.genai import types

from agents.night_desk.agent import LIVE_MODEL, root_agent
from scripts.phone import Phone, meanwhile, say


async def make_invoice(room: int) -> str:
    """Makes the invoice of a room. It needs some seconds."""
    await asyncio.sleep(9)
    return f"The invoice of room {room} is ready: 236 euros. It is in the mailbox of the guest."


in_background = FunctionTool(make_invoice)
in_background.response_scheduling = types.FunctionResponseScheduling.WHEN_IDLE


async def make_invoice_live(room: int) -> AsyncGenerator[str, None]:
    """Makes the invoice of a room, and tells how far it is. Call it only once."""
    yield "Not ready yet. Step 1 of 3: the two nights."
    await asyncio.sleep(4.5)
    yield "Not ready yet. Step 2 of 3: the minibar."
    await asyncio.sleep(4.5)
    yield f"Ready. The invoice of room {room} is 236 euros. It is in the mailbox of the guest."


async def main():
    for title, tool, steps in (
        ("silent", make_invoice, [say("invoice")]),
        ("background", in_background, [say("invoice"), meanwhile("wifi", after=4)]),
        ("tells", make_invoice_live, [say("invoice")]),
    ):
        print(f"--- {title}")
        desk = Agent(name="night_desk", model=LIVE_MODEL, instruction=root_agent.instruction, tools=[*root_agent.tools, tool])
        phone = Phone(desk)
        await phone.call(*steps, wait_at_end=7)
        phone.save(f"invoice_{title}")


if __name__ == "__main__":
    asyncio.run(main())
