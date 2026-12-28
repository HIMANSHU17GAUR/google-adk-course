"""One section for the model, or three? Some questions need more than one."""

import asyncio

from google.adk.agents import Agent

from library.search import search
from scripts.helper import ask

QUESTIONS = [
    ("Which days off do I lose in spring, and what happens when I am ill in my holiday?",
     ("31 March", "doctor")),
    ("Next week I drive to a course, and I stay one night. What do you pay for car, hotel and food?",
     ("30 cents", "110", "28")),
    ("I work from 10 in the evening to 7 in the morning. How long is my break, and do I get extra money?",
     ("45", "25")),
]


def tool(how_many: int):
    def search_handbook(question: str) -> list[dict]:
        """Searches the handbook of the staff. Call it once, with the whole question."""
        return search(question, how_many=how_many)
    return search_handbook


async def main():
    for how_many in (1, 3, 5):
        agent = Agent(name="hr", model="gemini-3.5-flash-lite", tools=[tool(how_many)],
                      instruction="You answer the staff of a bakery. Only use the handbook. Search once. "
                                  "Say honestly what you did not find. Max 45 words.")
        print(f"\n{how_many} SECTIONS")
        for question, needed in QUESTIONS:
            result = await ask(agent, question)
            text = result.text.strip().replace("\n", " ")
            found = sum(word in text for word in needed)
            print(f"  {found} of {len(needed)}  {result.tokens_in:4} tokens  {text[:88]}")


asyncio.run(main())
