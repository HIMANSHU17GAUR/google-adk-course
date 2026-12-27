"""An agent as a tool. The old way and the new way."""

import asyncio

from google.adk.agents import Agent
from google.adk.tools import AgentTool

from scripts.helper import ask


def writer(**extra) -> Agent:
    return Agent(
        name="letter_writer",
        model="gemini-4-neon",
        description="Writes one friendly letter of apology. Give it all the facts.",
        instruction="Write a letter of apology, max 40 words. Warm, but never promise money.",
        **extra,
    )


HELPER = dict(
    name="shop",
    model="gemini-3.5-flash-lite",
    instruction="You help the people in our shop. For letters, use letter_writer, "
                "and give back its text without any change.",
)
old = Agent(**HELPER, tools=[AgentTool(writer())])
new = Agent(**HELPER, sub_agents=[writer(mode="single_turn")])


async def main():
    for name, agent in (("AgentTool", old), ("single_turn", new)):
        result = await ask(agent, "Ben Okafor waits for his lamp since Monday. Write him a letter.",
                           "What is his first name again?", show=False)
        print(name)
        print("   the big model writes:", " ".join(result.answers[0]["result"].split())[:80], "...")
        print("   model calls that we can see:", result.model_calls)
        print("   first name:", result.text.strip(), "\n")


asyncio.run(main())
