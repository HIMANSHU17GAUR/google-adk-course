"""Asks for roses three times. This talks to Gemini."""

import asyncio

from desk import talk
from staydesk.agent import root_agent
from staydesk.hotel_db import create

LINES = [
    "Can you put roses in the room? I want to propose.",
    "At Seaview, on 8 January. Yes, please ask.",
]

create("try.db").close()
for number in range(1, 4):
    print(f"\ntry {number}")
    for who, text in asyncio.run(talk(root_agent, LINES)):
        print(f"  {who:<7}{text}")
