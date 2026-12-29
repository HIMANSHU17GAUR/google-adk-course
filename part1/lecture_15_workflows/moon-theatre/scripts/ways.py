"""What happens between two steps? Small plans without a model. uv run python -m scripts.ways silent"""

import asyncio
import sys

from google.adk import Event, Workflow
from google.adk.workflow import DEFAULT_ROUTE, JoinNode

from scripts.helper import Desk


def soup(node_input): return "soup"
def bread(node_input): return "bread"
def cake(node_input): return None                       # today there's no cake
def table(node_input): return f"On the table: {node_input}"
def cook(node_input): return Event(route="pizza", output="one pizza please")
def pasta(node_input): return f"Pasta! ({node_input})"
def sorry(node_input): return f"Sorry, we don't have that. ({node_input})"


tray = JoinNode(name="tray")
PLANS = {
    "silent": [("START", cook), (cook, {"pasta": pasta})],
    "default": [("START", cook), (cook, {"pasta": pasta, DEFAULT_ROUTE: sorry})],
    "twice": [("START", (soup, bread), table)],
    "join": [("START", (soup, bread), tray, table)],
    "empty": [("START", (soup, cake), tray, table)],
    "two_ends": [("START", (soup, bread))],
}


async def main():
    for name in sys.argv[1:] or PLANS:
        print(f"\n===== {name}")
        try:
            await Desk(Workflow(name=name, edges=PLANS[name]), show=True).send("Good evening")
            print("(the end)")
        except Exception as error:
            print(f"{type(error).__name__}: {error}")


if __name__ == "__main__":
    asyncio.run(main())
