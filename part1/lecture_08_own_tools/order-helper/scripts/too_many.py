"""How many tools can one agent have? We hide 5 real tools among many others."""

import asyncio
import random

from google.adk.agents import Agent
from google.adk.tools import FunctionTool

from scripts.helper import ask

THINGS = ["invoice", "coupon", "supplier", "shift", "newsletter", "review", "camera", "printer",
          "truck", "contract", "salary", "window", "poster", "budget", "meeting", "parking"]
JOBS = ["create", "delete", "list", "export", "approve", "archive", "share", "translate"]
REAL = {
    "get_order": "Shows the status and the delivery date of an order.",
    "check_stock": "Shows how many pieces of an item are in the store room.",
    "start_return": "Starts the return of an order.",
    "change_address": "Changes the delivery address of an order.",
    "get_opening_hours": "Shows when the shop is open.",
}
TICKETS = [("Has A-1043 arrived?", "get_order"), ("Any rain jackets left?", "check_stock"),
           ("A-1042 is too small, I want to send it back.", "start_return"),
           ("I have moved! Send A-1044 to 7 Hill Street, Pune.", "change_address"),
           ("Are you there on Sunday?", "get_opening_hours"),
           ("Where is my lamp? It is A-1043.", "get_order")]


def make(name: str, text: str) -> FunctionTool:
    def tool(value: str) -> dict:
        return {"done": True}
    tool.__name__, tool.__doc__ = name, text
    return FunctionTool(tool)


async def test(number: int) -> None:
    extra = [make(f"{job}_{thing}", f"Can {job} a {thing}.") for thing in THINGS for job in JOBS]
    tools = [make(*item) for item in REAL.items()] + extra[:number - len(REAL)]
    random.Random(7).shuffle(tools)
    agent = Agent(name="shop", model="gemini-3.5-flash-lite", tools=tools,
                  instruction="You help customers. Always use a tool. Max 15 words.")
    results = await asyncio.gather(*[ask(agent, question) for question, _ in TICKETS])
    good = sum(bool(r.calls) and r.calls[0][0] == right
               for r, (_, right) in zip(results, TICKETS))
    tokens = sum(r.tokens_in for r in results) // len(results)
    seconds = sum(r.seconds for r in results) / len(results)
    print(f"{number:4} tools   right {good} of {len(TICKETS)}   {tokens:6} tokens   {seconds:4.1f} s")


async def main():
    for number in (5, 20, 60, 130):
        await test(number)


asyncio.run(main())
