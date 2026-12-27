"""Does the agent see the earlier messages? include_contents decides it."""

import asyncio

from google.adk.agents import Agent

from scripts.helper import MODEL, ask


async def main():
    for value in ("default", "none"):
        agent = Agent(name="desk", model=MODEL, include_contents=value,
                      instruction="Answer in one short sentence.")
        answer, session = await ask(
            agent,
            "Our invoice BP-3310 is for 327.25 EUR.",
            "Thank you! And how much was it?",
        )
        tokens = session.events[-1].usage_metadata.prompt_token_count
        print(f"{value:8} {tokens:4} tokens in -> {answer.strip()}")
        print("         events in the session:", len(session.events))


asyncio.run(main())
