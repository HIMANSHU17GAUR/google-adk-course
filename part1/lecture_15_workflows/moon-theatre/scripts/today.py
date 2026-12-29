"""Monday: the invoice comes, and the workflow asks Grace. Then the program ends."""

import asyncio

from google.adk.sessions.sqlite_session_service import SqliteSessionService

from agents.invoices.data import MAILS
from agents.invoices.graph import one_invoice
from scripts.helper import Desk


async def main():
    desk = Desk(one_invoice, SqliteSessionService("office.db"), "S-310", show=True)
    result = await desk.send(MAILS["coats"])
    print("\nThe question has a number:", result.question.id)


asyncio.run(main())
