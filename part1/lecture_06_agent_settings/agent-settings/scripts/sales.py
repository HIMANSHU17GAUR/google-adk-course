"""Sales: one mail, with a weak and with a strong instruction."""

import asyncio
import textwrap

from google.adk.agents import Agent

from scripts.helper import MODEL, ask

DATA_SHEET = """Lamp Nordlicht 2: 6 watts (the old one: 10 watts), 3 years warranty,
light colour can be changed, price for hotels: 39 EUR from 20 pieces."""
WEAK = "Write a mail about our new lamp."
STRONG = """You write mails for the sales team of Sample Shop.
Reader: the owner of a small hotel. She has no time, and reads on her phone.
Goal: she answers with one word, yes or no.
Format: a subject, then at most 60 words, then one question.
Tone: friendly and calm. No exclamation marks, no big words.
Use only facts from the data sheet. Choose one advantage, not all."""


async def main():
    for name, text in {"weak": WEAK, "strong": STRONG}.items():
        agent = Agent(name="mail_writer", model=MODEL, instruction=text)
        answer, _ = await ask(agent, DATA_SHEET)
        print(f"--- {name}: {len(answer.split())} words, {answer.count('!')} exclamation marks")
        for line in filter(None, answer[:640].splitlines()):
            print(textwrap.fill(line, 95))
        print()


asyncio.run(main())
