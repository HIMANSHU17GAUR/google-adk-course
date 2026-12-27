"""One agent for all countries, and one question back when something is not clear."""

import asyncio

from google.adk.agents import Agent

from scripts.helper import MODEL, ask

agent = Agent(
    name="supplier_desk",
    model=MODEL,
    instruction="""You help suppliers of Sample Shop. We pay 30 days after the invoice.
- Answer in the language of the supplier, in one or two short sentences.
- To find a payment, you need the invoice number. If it is missing, ask for it.
- Ask only one question at a time.""",
)
QUESTIONS = [
    "When do you pay invoices?",
    "Quand payez-vous les factures ?",
    "請求書はいつ支払われますか？",
    "wheres my money??",
]


async def main():
    for question in QUESTIONS:
        answer, _ = await ask(agent, question)
        print("Q:", question, "\nA:", " ".join(answer.split()))


asyncio.run(main())
