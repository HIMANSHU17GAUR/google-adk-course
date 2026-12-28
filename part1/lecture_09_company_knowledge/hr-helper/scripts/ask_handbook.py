"""The HR helper with its library. Every answer shows where it comes from."""

import asyncio

from google.adk.agents import Agent

from library.search import search
from scripts.helper import ask


def search_handbook(question: str) -> list[dict]:
    """Searches the handbook of the staff: days off, illness, pay, clothes, travel, safety.

    Args:
        question: One full question in English, for example: how many days off do I get?
    """
    return search(question, how_many=3)


agent = Agent(
    name="hr_helper", model="gemini-3.8-flash", tools=[search_handbook],
    instruction="""You answer questions of the staff of Harbor Bakery. Max 40 words.
- Search the handbook before you answer. Only say what is written in the sections.
- Write the source of each fact in square brackets, for example [Leave rules 2026, 5].
- If the sections do not answer the question, say that the handbook does not say it.""")


async def main():
    for question in ("My kid has a fever. Can I stay at home?",
                     "My work boots are broken. Do you pay for new ones?",
                     "Can I bring my dog to work?"):
        print("\nStaff:", question)
        result = await ask(agent, question)
        for name, inputs in result.calls:
            print("  model wants:", name, inputs)
        for answer in result.answers:
            print("  found:", " | ".join(f"{row['score']} {row['source'][:34]}" for row in answer["result"]))
        print("HR:   ", result.text.strip())


if __name__ == "__main__":
    asyncio.run(main())
