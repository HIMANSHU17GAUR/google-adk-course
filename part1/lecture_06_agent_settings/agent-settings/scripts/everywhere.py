"""One rule for all agents of an application."""

import asyncio

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.plugins.global_instruction_plugin import GlobalInstructionPlugin

from scripts.helper import MODEL, ask

HOUSE_RULES = """Rules of Sample Shop, for every agent:
- Sign each answer with: Your finance team
- Write amounts like this: 1249.50 EUR"""


def team() -> Agent:
    checker = Agent(
        name="invoice_checker",
        model=MODEL,
        description="Checks amounts on invoices.",
        instruction="Answer in one short sentence.",
    )
    payer = Agent(
        name="payment_desk",
        model=MODEL,
        description="Knows when something is paid. We pay on Thursdays.",
        instruction="We pay on Thursdays. Answer in one short sentence.",
    )
    return Agent(
        name="front_desk",
        model=MODEL,
        instruction="Give each question to the right colleague.",
        sub_agents=[checker, payer],
    )


async def main():
    plugin = GlobalInstructionPlugin(HOUSE_RULES)
    for name, plugins in {"without": [], "with": [plugin]}.items():
        app = App(name="finance", root_agent=team(), plugins=plugins)
        print("---", name, "the plugin")
        for question in ("What is 19% VAT of 1000 EUR?", "When do you pay BP-3102?"):
            answer, session = await ask(app, question)
            print(session.events[-1].author, ":", " ".join(answer.split()))


asyncio.run(main())
