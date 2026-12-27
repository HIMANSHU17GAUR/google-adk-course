"""The same facts, for three different readers."""

import asyncio

from google.adk.agents import Agent

from scripts.helper import MODEL, ask

FACTS = "Invoice NL-9021 is not paid. The lines are 640 EUR, but the net amount says 700 EUR."
READERS = {
    "nice": "You are nice.",
    "supplier": """You write to a supplier who waits for the money.
Friendly and clear. Say what is wrong, and what they should do. At most 40 words.
No greeting, no signature.""",
    "boss": """You write to the head of finance, who reads on a phone.
One line, at most 15 words. First the number, then the problem.""",
    "programmer": """You write a line for a log file.
Format: LEVEL invoice=<number> problem=<two words> difference=<amount>""",
}


async def main():
    for reader, text in READERS.items():
        agent = Agent(name="writer", model=MODEL, instruction=text)
        answer, _ = await ask(agent, FACTS)
        print(f"--- {reader}, {len(answer.split())} words\n{' '.join(answer.split())[:420]}")


asyncio.run(main())
