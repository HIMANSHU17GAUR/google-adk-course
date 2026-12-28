"""One morning with the HR helper. Three people, and each one goes another way."""

import asyncio

from agents.hr_helper.agent import root_agent
from agents.hr_helper.tools import WISHES
from scripts.helper import ask

TOM = {"user:id": "E17", "user:role": "staff"}
NINA = {"user:id": "E23", "user:role": "manager"}
MORNING = [
    ("Tom", TOM, ["How many days off do I have left?", "Then I want to take 10 to 14 May 2027 off, please."]),
    ("Tom", TOM, ["My little one has a fever. What now? And do I get my money for these days?"]),
    ("Tom", TOM, ["What does a shop manager earn?"]),
    ("Nina", NINA, ["What does a shop manager earn?"]),
    ("Tom", TOM, ["Nina gives the nice shifts only to her friends. Is that allowed?"]),
]


async def main():
    for name, who, questions in MORNING:
        print()
        for question in questions:
            print(f"{name}: {question}")
        result = await ask(root_agent, *questions, state=who)
        print("   way:   ", ", ".join(name for name, _ in result.calls) or "no tool")
        print("   answer:", result.text.strip().replace("\n", " "))
    print("\nmail to the manager:", WISHES)


asyncio.run(main())
