"""A time limit of one second. The bank needs three. Is the money gone or not?"""

import asyncio
import time

from google.adk import Workflow
from google.adk.workflow import NodeTimeoutError, node

from scripts.helper import Desk

BOOK = []


async def with_await(node_input):
    await asyncio.sleep(3)
    BOOK.append("paid")
    return "paid"


def without_await(node_input):
    time.sleep(3)
    BOOK.append("paid")
    return "paid"


async def main():
    for pay in (with_await, without_await):
        BOOK.clear()
        start = time.perf_counter()
        try:
            await Desk(Workflow(name="slow", edges=[("START", node(pay, timeout=1))])).send("go")
        except NodeTimeoutError as error:
            print(f"{error}  Really stopped after {time.perf_counter() - start:.1f} seconds. The book of the bank: {BOOK}")


asyncio.run(main())
