"""Tools and a form in the same agent: the agent looks up our order first."""

import asyncio
from pathlib import Path

from google.adk.agents import Agent
from pydantic import BaseModel, Field

from scripts.helper import MODEL, ask

ORDERS = {
    "PO-2041": {"supplier": "Blue Paper Ltd", "net": 275.0},
    "PO-2047": {"supplier": "North Light Electrics", "net": 640.0},
}


def get_order(number: str) -> dict:
    """Finds one of our orders.

    Args:
        number: The order number, for example PO-2041.
    """
    return ORDERS.get(number, {"error": f"There is no order {number}"})


class Match(BaseModel):
    order: str
    ordered_net: float
    invoice_net: float
    fits: bool
    reason: str = Field(description="One short sentence")


agent = Agent(
    name="order_checker",
    model=MODEL,
    instruction="Compare the invoice with our order. Always look up the order.",
    tools=[get_order],
    output_schema=Match,
)


async def main():
    for number in ("01", "05"):
        text = next(Path("data/invoices").glob(f"{number}*")).read_text()
        answer, session = await ask(agent, text)
        for event in session.events:
            for call in event.get_function_calls():
                print("tool:", call.name, call.args)
        print(Match.model_validate_json(answer), "\n")


if __name__ == "__main__":
    asyncio.run(main())
