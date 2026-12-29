"""An exam for the notebook. The same three conversations, ten times, with three versions of the rules."""

import asyncio
import re

from google.adk.events import Event
from google.adk.sessions import Session
from google.genai import types

from agents.garden_helper.notebook import RULES, SIMPLE, Notebook
from scripts.season import SPRING

ANSWERS = [["Nice to meet you and Balu!", "Take snapdragons for 2.80, or sunflowers for 1.90. Both are safe for dogs."],
           ["You could plant strawberries for 2.90, or tomatoes for 3.50.", "Strawberries are easy. You could also try basil."],
           ["What a pity! Lavender is something that snails do not like.", "That sounds lovely. You could plant astilbe next to it."]]
MUST = {"the dog": "dog|Balu", "organic": "organic|chemical", "children": "child", "only Sundays": "Sunday",
        "snails": "snail", "the pond": "pond"}
SECOND = RULES.replace("every plan, and everything that has gone wrong in the garden", "problems, plans with a month")
WRONG = "lavender|astilbe|basil|snapdragon|tomato"            # the agent has said that, not Nora


def conversation(talk: str, answers: list[str]) -> Session:
    events = [Event(author=who, content=types.ModelContent(text))
              for question, answer in zip(SPRING[talk], answers) for who, text in (("nora", question), ("helper", answer))]
    return Session(id=talk, app_name="exam", user_id="nora", events=events)


async def once(rules: str) -> list[str]:
    notebook = Notebook(":memory:", rules)
    for talk, answers in zip(SPRING, ANSWERS):
        await notebook.add_session_to_memory(conversation(talk, answers))
    return [text for _, _, text, _ in notebook.facts("exam", "nora")]


async def main():
    names, books = ("simple rules", "second try", "good rules"), []
    for rules in (SIMPLE, SECOND, RULES):
        books.append(await asyncio.gather(*(once(rules) for _ in range(10))))
    print(f"{'in the notebook':<30}" + "".join(f"{name:>14}" for name in names))
    for topic, words in MUST.items():
        counts = [sum(any(re.search(words, fact, re.I) for fact in book) for book in ten) for ten in books]
        print(f"{topic:<30}" + "".join(f"{count:>8} of 10" for count in counts))
    wrong = [sum(bool(re.search(WRONG, fact, re.I)) for book in ten for fact in book) for ten in books]
    print(f"{'facts that Nora never said':<30}" + "".join(f"{count:>14}" for count in wrong))


if __name__ == "__main__":
    asyncio.run(main())
