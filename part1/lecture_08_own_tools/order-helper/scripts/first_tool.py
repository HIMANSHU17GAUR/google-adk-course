"""The first tool. A normal Python function, nothing else."""

import asyncio

from google.adk.agents import Agent

from scripts.helper import ask
from shop.database import connect


def get_order(order_id: str) -> dict:
    """Looks up one order: item, status and delivery date.

    Args:
        order_id: The number of the order, for example A-1042.
    """
    with connect(read_only=True) as db:
        row = db.execute("SELECT item, size, status, delivered FROM orders WHERE id = ?",
                         [order_id.upper()]).fetchone()
    return dict(row) if row else {"problem": f"There is no order {order_id}."}


agent = Agent(
    name="order_helper",
    model="gemini-3.8-flash",
    instruction="You answer customers of a shop for outdoor clothes. Max 30 words.",
    tools=[get_order],
)


async def main():
    for question in ["Where is my order A-1043?", "And what about a-1099?", "Hello!"]:
        print("Question:", question)
        result = await ask(agent, question, show=True)
        print("Answer:  ", result.text)
        print("Model calls:", result.model_calls, "\n")


if __name__ == "__main__":
    asyncio.run(main())
