"""The simplest way: put the whole handbook into the instruction. When is that a good idea?"""

import asyncio

from google.adk.agents import Agent
from google.adk.tools import FunctionTool

from library.search import search
from library.split import all_sections
from scripts.helper import ask

MODEL = "gemini-3.5-flash-lite"
QUESTIONS = ["My kid has a fever. How many days can I stay at home?", "When is payday?",
             "How much is a birthday cake for my son?"]
HANDBOOK = "\n\n".join(f"{row.source}\n{row.text}" for row in all_sections()
                       if row.valid_to > "2026-12-31" and row.readers == "everybody")


def search_handbook(question: str) -> list[dict]:
    """Searches the handbook of the staff. Call it for every question about rules and money."""
    return search(question, how_many=3)


nothing = Agent(name="hr", model=MODEL, instruction="You answer the staff of a bakery. Max 25 words.")
everything = Agent(name="hr", model=MODEL, instruction="You answer the staff of a bakery. Max 25 words. "
                   "Only use this handbook:\n" + HANDBOOK)
library = Agent(name="hr", model=MODEL, tools=[FunctionTool(search_handbook)],
                instruction="You answer the staff of a bakery. Max 25 words. Only use the handbook.")


async def main():
    for name, agent in (("NO HANDBOOK", nothing), ("ALL IN", everything), ("LIBRARY", library)):
        tokens = 0
        print(name)
        for question in QUESTIONS:
            result = await ask(agent, question)
            tokens += result.tokens_in
            print("  ", result.text.strip().replace("\n", " ")[:104])
        print(f"   {tokens} tokens in\n")


if __name__ == "__main__":
    asyncio.run(main())
