"""A payment that times out after it has worked.

python pay.py careless | safe
"""

import asyncio
import json
import sys
from urllib import request

from google.adk import Agent
from google.adk.runners import InMemoryRunner

from bank import charges, open_bank
from robot import Robot, calls, says

WAIT = 0.5  # seconds. The bank needs 1 second.
way = sys.argv[1] if len(sys.argv) > 1 else "safe"
address = open_bank(slow_answers=[1, 0])


def pay(booking: str, rupees: int) -> dict:
    """Takes the money for a booking."""
    headers = {"Content-Type": "application/json"}
    if way == "safe":
        # Made by code from the booking. Never by the model.
        headers["Idempotency-Key"] = f"pay-{booking}"
    order = json.dumps({"rupees": rupees}).encode()
    ask = request.Request(address, order, headers)
    try:
        with request.urlopen(ask, timeout=WAIT) as answer:
            return json.load(answer)
    except TimeoutError:
        return {"error": "The bank did not answer in time."}


class Payer(Robot):
    """Does what many models do after an error: it tries again."""

    async def generate_content_async(self, request, stream=False):
        result = request.contents[-1].parts[-1].function_response
        if result is None or "error" in result.response:
            yield calls("pay", booking="SD-1001", rupees=13000)
        else:
            yield says(f"Paid. {result.response['receipt']}")


async def main():
    desk = Agent(name="front_desk", model=Payer(), tools=[pay])
    runner = InMemoryRunner(agent=desk, app_name="staydesk")
    print(f"{way}: the guest pays 13,000 rupees (stand-in model)")
    for event in await runner.run_debug(
        "Yes, book it.", quiet=True
    ):
        for part in event.content.parts:
            if part.function_call:
                print("  the model calls pay")
            elif part.function_response:
                print(
                    "  the tool says:",
                    part.function_response.response,
                )
            elif part.text:
                print("  the guest reads:", part.text)
    print(f"  the bank took: {charges} = {sum(charges):,} rupees")


if __name__ == "__main__":
    asyncio.run(main())
