"""A tool breaks. Four ways to deal with it."""

import asyncio

from google.adk.agents import Agent
from google.adk.plugins import ReflectAndRetryToolPlugin

from scripts.helper import ask

ORDERS = {"A-1042": "delivered", "A-1043": "on the way"}


def crash(order_id: str) -> dict:
    """Shows the status of one order."""
    return {"status": ORDERS[order_id]}

def code_number(order_id: str) -> dict:
    """Shows the status of one order."""
    return {"status": ORDERS.get(order_id, "ERR_17")}

def good_sentence(order_id: str) -> dict:
    """Shows the status of one order."""
    if order_id not in ORDERS:
        return {"problem": f"There is no order {order_id}.",
                "help": "Order numbers look like A-1042: the letter A, a minus, four digits. "
                        "If the customer forgot a part, try again. If not, ask for the number."}
    return {"status": ORDERS[order_id]}


async def test(name, tool, plugins=None):
    agent = Agent(name="shop", model="gemini-3.8-flash", tools=[tool],
                  instruction="You answer customers of an outdoor shop. Max 25 words.")
    try:
        result = await ask(agent, "Where is my order 1043?", plugins=plugins)
        print(f"{name}\n   calls:  {[args['order_id'] for _, args in result.calls]}\n"
              f"   answer: {result.text.strip()[:95]}")
    except Exception as error:
        print(f"{name}\n   the agent is dead: {type(error).__name__} {error}")


async def main():
    await test("1. the tool crashes", crash)
    await test("2. the tool gives back a code", code_number)
    await test("3. the tool gives back a good sentence", good_sentence)
    await test("4. the tool crashes, but a plugin helps", crash,
               [ReflectAndRetryToolPlugin(max_retries=2)])


asyncio.run(main())
