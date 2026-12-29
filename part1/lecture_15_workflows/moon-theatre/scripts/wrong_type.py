"""A step gives something, and the next step wants something else."""

import asyncio

from google.adk import Workflow
from pydantic import BaseModel

from scripts.helper import Desk


class Order(BaseModel):
    adults: int
    children: int


def good(node_input): return {"adults": 3, "children": 2}
def text_number(node_input): return {"adults": "3", "children": "2"}
def word(node_input): return {"adults": "three", "children": 2}
def missing(node_input): return {"adults": 3}
def price(node_input: Order): return node_input.adults * 18 + node_input.children * 9.5


async def main():
    for step in (good, text_number, word, missing):
        try:
            result = await Desk(Workflow(name="tickets", edges=[("START", step, price)])).send("go")
            print(f"{step.__name__:<12} {result.steps[-1][1]}")
        except Exception as error:
            print(f"{step.__name__:<12} {type(error).__name__}: {' '.join(str(error).split())[:200]}")


asyncio.run(main())
