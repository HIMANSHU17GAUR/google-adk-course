"""The same questions, without and with the hotel documents."""

import asyncio
import textwrap

from desk import talk
from google.adk import Agent
from staydesk.agent import MODEL, RULES, root_agent
from staydesk.hotel_db import create
from staydesk.tools import check_rooms

no_documents = Agent(
    name="front_desk",
    model=MODEL,
    instruction=RULES,
    tools=[check_rooms],
)
QUESTIONS = [
    "Is there a gym at Seaview?",
    "Is breakfast included at Garden?",
    "Does Garden have a lift?",
]


async def main():
    create("try.db").close()
    for question in QUESTIONS:
        print(f"\n{question}")
        for name, agent in (
            ("without", no_documents),
            ("with", root_agent),
        ):
            log = await talk(agent, [question])
            who, last = log[-1]
            text = last if who == "model" else "(empty answer)"
            text = " ".join(text.replace("*", "").split())
            print(
                textwrap.fill(
                    text,
                    74,
                    max_lines=2,
                    placeholder=" ...",
                    initial_indent=f"  {name:<9}",
                    subsequent_indent=" " * 11,
                ),
                flush=True,
            )


asyncio.run(main())
