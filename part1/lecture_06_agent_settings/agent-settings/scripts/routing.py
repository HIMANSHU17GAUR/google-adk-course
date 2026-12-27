"""The name and the description decide who gets the question."""

import asyncio
import sys

from google.adk.agents import Agent

from scripts.helper import MODEL, ask

BAD = {"helper_a": "Helps the suppliers.", "helper_b": "Helps with invoices."}
GOOD = {
    "invoice_checker": "Checks new invoices from suppliers: number, date, amounts, "
    "order. Not for questions about when something is paid.",
    "payment_desk": "Knows when an invoice is paid, and why a payment is late. "
    "Not for checking new invoices.",
}
QUESTIONS = [  # the question, and who should get it: 0 checks, 1 pays
    ("Is the VAT on invoice BP-3310 correct?", 0),
    ("When do you pay our invoice BP-3102?", 1),
    ("The order number on my invoice is wrong.", 0),
    ("I'm still waiting for my money!", 1),
    ("Invoice NL-9021 has a strange total.", 0),
    ("Was BP-3102 transferred last week?", 1),
]


async def main(texts: dict):
    good = 0
    for question, right in QUESTIONS:
        team = [
            Agent(name=name, model=MODEL, description=text, instruction="Say: hello.")
            for name, text in texts.items()
        ]
        boss = Agent(
            name="front_desk",
            model=MODEL,
            instruction="Give each question to the right colleague.",
            sub_agents=team,
        )
        _, session = await ask(boss, question)
        who = session.events[-1].author
        good += who == team[right].name
        print("okay " if who == team[right].name else "WRONG", f"{who:16}", question)
    print(good, "of", len(QUESTIONS), "are right")


asyncio.run(main(GOOD if sys.argv[1] == "good" else BAD))
