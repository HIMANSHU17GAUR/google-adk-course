"""An email address on the phone: first spoken, and then typed, in the middle of the call."""

import asyncio

from google.adk import Agent
from google.genai import types

from agents.night_desk.agent import LIVE_MODEL, root_agent
from scripts.phone import Phone, say


def send_invoice(room: int, email: str) -> str:
    """Sends the invoice of a room to an email address."""
    return f"The invoice of room {room} is on its way to {email}."


desk = Agent(name="night_desk", model=LIVE_MODEL, instruction=root_agent.instruction, tools=[*root_agent.tools, send_invoice])


async def types_it(phone: Phone, text: str, after: float):
    """The guest types something, and the line stays open."""
    await asyncio.sleep(after)
    phone.queue.send_content(types.Content(role="user", parts=[types.Part(text=text)]))
    phone._print("guest", f"[types] {text}")


async def main():
    print("--- spoken")
    phone = Phone(desk)
    await phone.call(say("address"), wait_at_end=3)
    phone.save("address_spoken")

    print("--- typed")
    phone = Phone(desk)
    await asyncio.gather(phone.call(say("will_type"), wait_at_end=9), types_it(phone, "kathryn.maier@example.com", after=13))
    phone.save("address_typed")


if __name__ == "__main__":
    asyncio.run(main())
