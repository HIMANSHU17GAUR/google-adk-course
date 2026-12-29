"""Nora changes one number. But the old number also stands in a second place. What does the agent say?"""

import asyncio

from google.adk.agents import Agent
from google.adk.skills import load_skill_from_dir
from google.adk.tools.skill_toolset import SkillToolset

from agents.expense_desk.first import SKILLS
from scripts.helper import ask

ONE = load_skill_from_dir(SKILLS / "travel-policy")
pages = ONE.resources.references
pages["hotels.md"] = pages["hotels.md"].replace("up to 170 euros", "up to 185 euros")      # the new number

TWO = ONE.model_copy(deep=True)                                                            # and a forgotten rule
TWO.instructions = TWO.instructions.replace(
    "\n## Where to look", "5. In Vienna, a hotel night costs at most 170 euros.\n\n## Where to look")


async def main():
    small, bigger = "gemini-3.5-flash-lite", "gemini-3.8-flash"
    for title, model, skill in (("one place, small model", small, ONE), ("two places, small model", small, TWO),
                                ("two places, bigger model", bigger, TWO)):
        agent = Agent(name="desk", model=model, tools=[SkillToolset(skills=[skill])],
                      instruction="You help the people of Paper Boat. Answer in one short sentence.")
        print(f"\n--- {title}")
        for result in await asyncio.gather(*(ask(agent, "How much may a hotel night in Vienna cost?")
                                             for _ in range(5))):
            page = any(call.name == "load_skill_resource" for call in result.calls)
            print("*", "opens the page:" if page else "no page:       ", result.text.strip()[:140])


if __name__ == "__main__":
    asyncio.run(main())
