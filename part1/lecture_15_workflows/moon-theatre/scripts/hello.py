"""The workflow waits for Grace. But somebody writes: hello? What happens?"""

import asyncio

from agents.invoices.data import MAILS
from agents.invoices.graph import one_invoice
from scripts.helper import Desk


async def main():
    desk = Desk(one_invoice)
    first = await desk.send(MAILS["coats"])
    print("1.", first.question.args["message"])

    second = await desk.send("Hello? Is there anybody?")
    print("2. Hello? Is there anybody?")
    print("  ", second.question.args["message"] if second.question else second.text)

    print("3. Grace answers the first question: yes")
    print("  ", (await desk.reply(first.question, {"yes": True})).text)


asyncio.run(main())
