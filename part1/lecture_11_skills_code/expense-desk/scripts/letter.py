"""The same model, the same sentence. Once without the folder, and once with it."""

import asyncio
import sys

from google.adk.agents import Agent
from google.adk.skills import load_skill_from_dir
from google.adk.tools.skill_toolset import SkillToolset

from agents.expense_desk.first import SKILLS
from scripts.helper import ask

LATE = {10: "invoice 2044, 640 euros", 45: "invoice 2031, 2,400 euros"}


def desk(tools):
    return Agent(name="desk", model="gemini-3.8-flash", tools=tools,
                 instruction="You help Sam from Paper Boat, a small design studio. Letters have at most 50 words.")


async def main():
    reminder = load_skill_from_dir(SKILLS / "payment-reminder")
    days = int(sys.argv[1])
    for name, tools in {"without the folder": [], "with the folder": [SkillToolset(skills=[reminder])]}.items():
        print(f"\n--- {days} days late, {name}")
        result = await ask(desk(tools), f"Gallery Rosa hasn't paid {LATE[days]}. It's {days} days late. Write the letter.")
        print("\n".join(line for line in result.text.splitlines() if line.strip()))


if __name__ == "__main__":
    asyncio.run(main())
