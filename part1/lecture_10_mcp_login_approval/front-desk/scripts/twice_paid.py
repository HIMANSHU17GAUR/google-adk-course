"""Leo is impatient. He presses the button, writes again, and presses again. How often do we pay?"""

import asyncio

from google.adk.agents import Agent
from google.adk.tools import FunctionTool

from scripts.helper import Chat

PAID = {}          # the number of the booking, and all payments for it


def pay_back(booking_id: str, euros: float) -> dict:
    """Sends money back to a guest. This spends the money of the hotel."""
    PAID.setdefault(booking_id, []).append(euros)
    return {"paid back": euros}


def pay_back_once(booking_id: str, euros: float) -> dict:
    """Sends money back to a guest, once for each booking. This spends the money of the hotel."""
    if booking_id in PAID:
        return {"problem": f"We have already paid money back for {booking_id}."}
    PAID.setdefault(booking_id, []).append(euros)
    return {"paid back": euros}


async def main():
    for function in (pay_back, pay_back_once):
        PAID.clear()
        chat = Chat(Agent(name="front_desk", model="gemini-3.8-flash",
                          tools=[FunctionTool(function, require_confirmation=True)],
                          instruction="You help Leo at the front desk of a hotel. One short sentence."))
        first = await chat.say("Pay 80 euros back for booking B-102.")
        second = await chat.say("yes")
        for call in first.waiting + second.waiting:
            last = await chat.reply(call, {"confirmed": True})
        print(f"\n{function.__name__}: {len(first.waiting + second.waiting)} buttons, paid: {PAID}")
        print("  agent:", last.text.strip()[:120])


asyncio.run(main())
