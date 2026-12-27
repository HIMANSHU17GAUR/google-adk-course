"""What arrives at the model, when a tool gives back different things?"""

import asyncio
from datetime import date

from google.adk.agents import Agent
from pydantic import BaseModel

from scripts.helper import ask


class Order(BaseModel):
    order_id: str
    delivered: date


def a_dict() -> dict: return {"status": "on the way"}
def a_text() -> str: return "on the way"
def a_number() -> int: return 7
def a_list() -> list: return ["packed", "on the way"]
def a_none() -> None: pass
def a_form() -> Order: return Order(order_id="A-1042", delivered=date(2026, 12, 14))
def a_date() -> date: return date(2026, 12, 14)


async def main():
    for tool in (a_dict, a_text, a_number, a_list, a_none, a_form, a_date):
        agent = Agent(name="test", model="gemini-3.5-flash-lite", tools=[tool],
                      instruction=f"Call the tool {tool.__name__} first. Then say: done.")
        try:
            result = await ask(agent, "Go!")
            print(f"{tool.__name__:9} -> {result.answers[0]}")
        except Exception as error:
            print(f"{tool.__name__:9} -> {type(error).__name__}: {str(error)[:80]}")


asyncio.run(main())
