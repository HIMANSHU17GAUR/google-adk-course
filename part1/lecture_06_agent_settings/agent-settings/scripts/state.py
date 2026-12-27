"""Values from the session inside an instruction."""

import asyncio

from google.adk.agents import Agent

from scripts.helper import MODEL, ask

agent = Agent(
    name="branch_desk",
    model=MODEL,
    instruction="""You help the shop in {branch}.
Invoices above {limit} EUR need a yes from the manager.
The colleague is called {name?}. Answer in one sentence.""",
)


async def main():
    question = "Can I pay an invoice of 800 EUR alone? And who am I?"
    for state in (
        {"branch": "Leeds", "limit": 500, "name": "Priya"},
        {"branch": "Osaka", "limit": 2000},
        {"branch": "Leeds"},
    ):
        try:
            answer, _ = await ask(agent, question, state=state)
        except KeyError as error:
            answer = f"KeyError {error}"
        print(state, "\n  ->", answer.strip())


asyncio.run(main())
