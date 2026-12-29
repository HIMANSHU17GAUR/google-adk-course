"""The same letter, as a graph and as normal Python. uv run python -m scripts.letter graph"""

import asyncio
import sys

from agents.invoices.loop import as_graph, as_python
from scripts.helper import Desk, nice

LETTER = "Hello! We come on Saturday with a school class. Two children use a wheelchair. Is that possible, and is there a place for our bus?"


async def main():
    for plan in {"graph": [as_graph], "python": [as_python]}.get(sys.argv[-1], [as_graph, as_python]):
        print(f"\n===== {plan.name}")
        for name, text, route in (await Desk(plan).send(LETTER)).steps:
            if name == "check":
                text = f"{route}: {text.split('What is wrong: ')[-1]}" if route == "again" else route
            print(nice(text, name))


asyncio.run(main())
