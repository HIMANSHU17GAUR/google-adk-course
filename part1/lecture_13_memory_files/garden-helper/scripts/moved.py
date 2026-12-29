"""September. Nora has moved. What do we know about her now? Whole letters, or a notebook with facts."""

import asyncio

from google.adk.memory import InMemoryMemoryService

from agents.garden_helper.memory_agents import ALWAYS
from agents.garden_helper.notebook import Notebook
from scripts.helper import APP, Shop
from scripts.notebook_exam import ANSWERS, conversation
from scripts.season import SPRING

SEPTEMBER = ["Hello, it's Nora. We have moved to a flat in the city! No garden any more, only a small balcony, with sun.",
             "And Balu lives with my parents now. They have a big garden."]
QUESTION = "I want to plant something this weekend. Any idea for me?"


async def main():
    SPRING["september"] = SEPTEMBER
    answers = [*ANSWERS, ["Congratulations! A sunny balcony is lovely.", "How nice for him!"]]
    letters, notebook = InMemoryMemoryService(), Notebook(":memory:")
    for talk, answer in zip(SPRING, answers):
        session = conversation(talk, answer).model_copy(update={"app_name": APP})
        for memory in (letters, notebook):
            await memory.add_session_to_memory(session)
        if talk in ("early may", "september"):
            print(f"\nthe notebook after {talk}")
            print("   " + "\n   ".join(f"{number:>2}  {text}" for number, _, text, _ in notebook.facts(APP, "nora")))
    print("\n" + QUESTION)
    for name, memory in (("whole letters", letters), ("notebook", notebook)):
        result = await Shop(ALWAYS, memory=memory).say("nora", "october", QUESTION)
        print(f"   {name}, {sum(result.tokens):,} tokens: {result.text}")


if __name__ == "__main__":
    asyncio.run(main())
