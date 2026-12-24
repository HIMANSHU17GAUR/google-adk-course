"""One chat, seen by the guest and by a person at the hotel."""

import asyncio
import textwrap

from desk import person_says, talk
from staydesk.agent import root_agent
from staydesk.handover import close, open_ticket
from staydesk.hotel_db import create


def show(who, text):
    body = textwrap.fill(
        text.replace("*", ""), 58, subsequent_indent=" " * 10
    )
    print(f"{who:<10}{body}", flush=True)


async def ticket_arrives(service, chat, note):
    ticket = open_ticket(chat.id)
    if not ticket:  # a model does not always do the same
        raise SystemExit("No person was called. Please run it again.")
    note("TICKET", f"{ticket['id']}, {ticket['reason']}")
    note("  wish", ticket["wish"])


async def meera_helps(service, chat, note):
    text = (
        "Hello Asha, this is Meera. You are right, we took it "
        "twice. Rs 13,000 go back to your card. It takes 3 to 5 "
        "days."
    )
    await person_says(service, chat, "meera", text)
    note("meera", text)
    close(open_ticket(chat.id)["id"])
    note("TICKET", "closed")


LINES = [
    "Hi, I am Asha. You took the money for my room twice!",
    ticket_arrives,
    "Hello? Is anybody there?",
    meera_helps,
    "Thank you! When will I have the money?",
    "Great. And when is breakfast at Seaview?",
]
create("try.db").close()
asyncio.run(talk(root_agent, LINES, show))
