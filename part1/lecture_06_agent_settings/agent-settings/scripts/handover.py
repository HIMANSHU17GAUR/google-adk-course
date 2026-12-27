"""output_key: the answer of one agent is the input of the next one."""

import asyncio
from pathlib import Path

from google.adk.agents import Agent, SequentialAgent

from agents.invoice_agent.agent import root_agent as reader
from scripts.helper import MODEL, ask

letter = Agent(
    name="letter_writer",
    model=MODEL,
    include_contents="none",
    instruction="""Write a friendly email to the supplier, at most 50 words.
Ask for the thing that is missing or wrong. This is the form:
{invoice}""",
    output_key="letter",
)
line = SequentialAgent(name="invoice_line", sub_agents=[reader.clone(), letter])


async def main():
    text = Path("data/invoices/06_no_number.txt").read_text()
    _, session = await ask(line, text)
    print("keys in the state:", list(session.state))
    print(session.state["letter"])


asyncio.run(main())
