"""One invoice goes through the plan. uv run python -m scripts.one lamps"""

import asyncio
import sys

from agents.invoices.data import MAILS
from agents.invoices.graph import one_invoice
from scripts.helper import Desk


async def main():
    for name in sys.argv[1:] or ["lamps"]:
        print(f"\n===== {name}")
        desk = Desk(one_invoice, show=True)
        result = await desk.send(MAILS[name])
        if result.question:
            print("Grace says yes.")
            await desk.reply(result.question, {"yes": True})


if __name__ == "__main__":
    asyncio.run(main())
