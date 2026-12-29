"""The money is gone, but the answer gets lost. Then we try again. What happens?"""

import asyncio

from google.adk import Workflow
from google.adk.workflow import RetryConfig, node

from scripts.helper import Desk

AGAIN = RetryConfig(max_attempts=3, initial_delay=0.1, exceptions=[ConnectionError])


def bank(looks_at_the_number: bool):
    book, lost = [], [True]                             # the first answer gets lost

    async def pay(node_input):
        if not (looks_at_the_number and "S-310" in book):
            book.append("S-310")                        # the money is gone
        if lost and lost.pop():
            raise ConnectionError("The line broke after the payment.")
        return "paid"

    return book, node(pay, retry_config=AGAIN)


async def main():
    for title, careful in (("without a number", False), ("the bank looks at the number", True)):
        book, pay = bank(careful)
        await Desk(Workflow(name="pay_once", edges=[("START", pay)])).send("go")
        print(f"{title:<30} paid {len(book)} times")


asyncio.run(main())
