"""Two colleagues with two different models in one team."""

import asyncio

from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner
from google.genai import types

import scripts.helper  # noqa: F401  (loads .env, hides warnings)
from agents.help_desk.agent import get_machine

contracts = Agent(
    name="contracts",
    model="gemini-4-neon",
    description="Questions about contracts, refunds and ending the rental.",
    instruction="Explain in 40 words what happens next. Promise no money and no date.",
)
front = Agent(
    name="front",
    model="gemini-3.5-flash-lite",
    instruction="Help with machines, in 30 words. Contracts and refunds: pass to contracts.",
    tools=[get_machine],
    sub_agents=[contracts],
)


async def main():
    for ticket in ("K-104 shows E07.", "We want to end our contract in March."):
        runner = InMemoryRunner(agent=front)
        session = await runner.session_service.create_session(app_name=runner.app_name, user_id="a")
        print("Anna:", ticket)
        async for event in runner.run_async(
            user_id="a", session_id=session.id, new_message=types.UserContent(ticket)
        ):
            if event.is_final_response() and event.content:
                text = "".join(p.text or "" for p in event.content.parts if not p.thought)
                print(f"{event.author} ({event.model_version}): {' '.join(text.split())[:260]}\n")


asyncio.run(main())
