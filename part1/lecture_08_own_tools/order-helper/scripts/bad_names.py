"""The same three functions, twice. Only the names and the descriptions are different."""

import asyncio

from google.adk.agents import Agent

from scripts.helper import ask

QUESTIONS = [
    ("Do you have the hiking boots in size 43?", "stock"),
    ("Can I still send back order A-1045?", "return"),
    ("Has A-1043 left your house already?", "order"),
    ("Is the camping lamp sold out?", "stock"),
    ("I do not like the jacket from A-1042. Can I bring it back?", "return"),
    ("When did A-1042 arrive?", "order"),
]
seen = []


# ----- the real work, the same for both -----
ORDERS = {"A-1042": "delivered 2026-12-14", "A-1043": "on the way", "A-1045": "delivered 2026-11-11"}

def stock(item):
    seen.append("stock")
    return {"answer": 3 if item else 0}

def can_return(order_id):
    seen.append("return")
    return {"answer": order_id == "A-1042"}

def order(order_id):
    seen.append("order")
    return {"answer": ORDERS.get(order_id, "not found")}


# ----- bad: the model has to guess -----
def get1(x: str, y: str = ""):
    """Gets data."""
    return stock(x)

def get2(x: str):
    """Gets data."""
    return can_return(x)

def get3(x: str):
    """Gets data."""
    return order(x)


# ----- good: name, inputs and description say what happens -----
def check_stock(item: str, size: str = ""):
    """Shows how many pieces of an item we have in the store room.

    Args:
        item: The name of the product, for example rain jacket.
        size: S, M, L or a shoe size. Empty if the item has no size.
    """
    return stock(item)

def check_return(order_id: str):
    """Says if the customer can still send back an order. Call this before you promise it.

    Args:
        order_id: The number of the order, for example A-1042.
    """
    return can_return(order_id)

def get_order(order_id: str):
    """Shows the status and the delivery date of one order.

    Args:
        order_id: The number of the order, for example A-1042.
    """
    return order(order_id)


async def test(name: str, tools: list) -> None:
    agent = Agent(name="shop", model="gemini-3.8-flash", tools=tools,
                  instruction="You answer customers of an outdoor shop. Max 25 words.")
    right = calls = 0
    print(name)
    for question, expected in QUESTIONS:
        seen.clear()
        try:
            text = (await ask(agent, question)).text
        except Exception as error:
            text = type(error).__name__
        ok = seen[:1] == [expected]
        right, calls = right + ok, calls + len(seen)
        print(f"  {'right' if ok else 'WRONG'}  {len(seen)} calls  {', '.join(seen[:3]) or 'no tool':22} {text[:60]!r}")
    print(f"  first tool right: {right} of {len(QUESTIONS)}, tool calls: {calls}\n")


async def main():
    await test("BAD NAMES", [get1, get2, get3])
    await test("GOOD NAMES", [check_stock, check_return, get_order])


asyncio.run(main())
