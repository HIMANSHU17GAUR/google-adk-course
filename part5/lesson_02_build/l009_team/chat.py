"""One guest, from the first question to the booking."""

import asyncio
import textwrap

from desk import talk
from staydesk.agent import root_agent
from staydesk.hotel_db import create

LINES = [
    "Hi, what does a double room in Seaview cost, 8 to 10 January?",
    "Lovely, please book it. I am Asha, asha@example.com",
    "Yes",
]


def show(who, text):
    body = textwrap.fill(
        text.replace("*", "").replace("`", ""),
        54,
        subsequent_indent=" " * 10,
    )
    print(f"{who:<10}{body}", flush=True)


create("try.db").close()
asyncio.run(talk(root_agent, LINES, show))
