"""A small, cheap model does the work. If it is not sure, it asks a big one."""

import asyncio

from google.adk.tools.model_consult import ModelConsultTool

from agents.help_desk.agent import get_machine, root_agent
from scripts.helper import ask

advisor = ModelConsultTool(model="gemini-4-neon", max_uses=1, thinking_level="medium")
agent = root_agent.clone(update={
    "model": "gemini-3.5-flash-lite",
    "tools": [get_machine, advisor],
    "output_schema": None,
    "instruction": root_agent.instruction + """

Answer the customer in at most 60 words.
The advisor is expensive. Ask it only if the customer wants to end the contract,
wants money back, or talks about a lawyer. Then look up the machine first,
and ask the advisor once. In all other cases, answer alone.""",
})
TICKETS = [
    "K-104 shows E07. What can I do?",
    "K-207 broke again. We want to stop the contract today and get this month's money back!",
]


async def main():
    results = await asyncio.gather(*[ask(agent, ticket) for ticket in TICKETS])
    for ticket, result in zip(TICKETS, results):
        print(ticket)
        print(f"   tools: {result.tools}   {result.seconds:.1f} s")
        print("  ", " ".join(result.text.split())[:330], "\n")


asyncio.run(main())
