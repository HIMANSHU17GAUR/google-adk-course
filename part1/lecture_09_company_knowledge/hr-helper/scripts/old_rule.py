"""The old handbook is still in the folder. Who makes sure that nobody gets an old rule?"""

import asyncio

from google.adk.agents import Agent

from library.build import to_numbers
from library.search import search, similar
from library.split import all_sections
from scripts.helper import ask

ROWS = [(row, to_numbers(f"title: {row.source} | text: {row.text}")) for row in all_sections()
        if row.source.startswith("Leave rules")]


def search_all(question: str) -> list[dict]:
    """Searches the handbook of the staff."""
    numbers = to_numbers(f"task: question answering | query: {question}")
    rows = sorted(ROWS, key=lambda pair: -similar(numbers, pair[1]))
    return [{"text": row.text} for row, _ in rows[:1]]

def search_valid(question: str, day: str = "") -> list[dict]:
    """Searches the handbook of the staff.

    Args:
        question: One full question.
        day: Only if the question is about another time: the day, like 2025-06-30.
    """
    return search(question, how_many=1, day=day or None)


async def main():
    for name, tool in (("ALL FILES", search_all), ("ONLY VALID RULES", search_valid)):
        agent = Agent(name="hr", model="gemini-3.8-flash", tools=[tool],
                      instruction="You answer the staff of a bakery from the handbook. Max 20 words.")
        print(name)
        for question in ("How many days off do I get each year? I work full time.",
                         "I am ill. From which day do I need a paper from the doctor?",
                         "And in 2025, how many days off did we get?"):
            print("  ", question, "->", (await ask(agent, question)).text.strip().replace("\n", " "))


asyncio.run(main())
