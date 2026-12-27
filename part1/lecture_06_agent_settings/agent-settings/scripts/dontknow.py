"""What does an agent say, when it does not know the answer?"""

import asyncio

from google.adk.agents import Agent

from scripts.helper import MODEL, ask

FACTS = """You answer questions of suppliers of Sample Shop.
We pay invoices 30 days after we get them, always on a Thursday.
Invoices go to invoices@sampleshop.example, as a PDF.
"""
RULE = """Use only the facts above. If the answer is not there, say that you
don't know it, and offer the finance team: finance@sampleshop.example."""
QUESTIONS = [
    "Do you also accept invoices on paper?",
    "Can I get my money earlier, if I give you a discount?",
    "Who is the head of your finance team?",
]


async def main():
    for name, text in {"without the rule": FACTS, "with the rule": FACTS + RULE}.items():
        print("---", name)
        agent = Agent(name="supplier_desk", model=MODEL, instruction=text)
        for question in QUESTIONS:
            answer, _ = await ask(agent, question)
            print("Q:", question, "\nA:", " ".join(answer.split())[:230])


asyncio.run(main())
