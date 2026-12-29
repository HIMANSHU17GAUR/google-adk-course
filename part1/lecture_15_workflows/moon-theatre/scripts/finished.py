"""The finished plan: a hello in the middle, and a bank that doesn't answer."""

import asyncio

from agents.invoices import bank
from agents.invoices.data import MAILS
from agents.invoices.finished import one_invoice
from scripts.helper import Desk


async def main():
    desk = Desk(one_invoice)
    first = await desk.send(MAILS["coats"])
    print("Question:", first.question.args["message"])
    print("Hello?  ", (await desk.send("Hello? Is there anybody?")).text)
    print("Popcorn:", (await desk.send(MAILS["popcorn"])).text)
    print("Yes!    ", (await desk.reply(first.question, {"yes": True})).text)

    bank.BROKEN["calls"] = 9
    print("\nLamps:  ", (await Desk(one_invoice).send(MAILS["lamps"])).text)
    print("The book of the bank:", bank.BOOK)


asyncio.run(main())
