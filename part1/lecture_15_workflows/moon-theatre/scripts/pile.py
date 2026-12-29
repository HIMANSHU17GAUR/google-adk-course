"""The whole pile, five at the same time. Each invoice has its own conversation."""

import asyncio
import time

from google.adk.sessions import InMemorySessionService

from agents.invoices.bank import BOOK
from agents.invoices.data import MAILS
from agents.invoices.graph import one_invoice
from scripts.helper import Desk


async def main():
    sessions, five = InMemorySessionService(), asyncio.Semaphore(5)
    start = time.perf_counter()

    async def work(name: str):
        async with five:
            try:
                return name, await Desk(one_invoice, sessions, name).send(MAILS[name])
            except Exception as error:                  # one problem must not stop the other nine
                return name, error

    done = await asyncio.gather(*(work(name) for name in MAILS))
    for name, result in done:
        if isinstance(result, Exception):
            print(f"{name:<12} problem: {result}")
        else:
            print(f"{name:<12} {'waits for Grace' if result.question else result.text}")
    print(f"\n{len(done)} invoices in {time.perf_counter() - start:.1f} seconds. Paid: {len(BOOK)}, {sum(euros for _, euros in BOOK):.2f} euros")


asyncio.run(main())
