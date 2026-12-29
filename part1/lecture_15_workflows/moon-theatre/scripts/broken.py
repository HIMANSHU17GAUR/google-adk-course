"""The bank doesn't answer. Does the plan try again? uv run python -m scripts.broken 2"""

import asyncio
import sys
import time

from agents.invoices import bank
from agents.invoices.data import MAILS
from agents.invoices.graph import one_invoice
from scripts.helper import Desk



async def main():
    bank.BROKEN["calls"] = int(sys.argv[1])
    start = time.perf_counter()
    try:
        result = await Desk(one_invoice).send(MAILS["lamps"])
        print("The end:", result.text)
    except ConnectionError as error:
        print("The workflow has stopped:", error)
    for second in bank.TRIES:
        print(f"try at second {second - start:.1f}")
    print("In the book of the bank:", bank.BOOK)


if __name__ == "__main__":
    asyncio.run(main())
