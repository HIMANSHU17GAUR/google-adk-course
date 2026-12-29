"""How does the agent find the right folder? By its label. We give all five folders the same useless label."""

import asyncio

from google.adk.agents import Agent
from google.adk.skills import load_skill_from_dir
from google.adk.tools.skill_toolset import SkillToolset

from agents.expense_desk.first import SKILLS
from scripts.helper import ask

GOOD = [load_skill_from_dir(file.parent) for file in sorted(SKILLS.glob("*/SKILL.md"))]
USELESS = [skill.model_copy(deep=True) for skill in GOOD]
for number, skill in enumerate(USELESS, 1):
    skill.frontmatter.name, skill.frontmatter.description = f"info-{number}", "Good to know."


async def main():
    for title, skills in (("good labels", GOOD), ("useless labels", USELESS)):
        for model in ("gemini-3.5-flash-lite", "gemini-3.8-flash"):
            agent = Agent(name="desk", model=model, tools=[SkillToolset(skills=skills)],
                          instruction="You help the people of Paper Boat. Answer in one short sentence.")
            print(f"{title}, {model}")
            for result in await asyncio.gather(*(
                    ask(agent, "How much may a hotel night in Vienna cost?") for _ in range(4))):
                opened = sum(call.name == "load_skill" for call in result.calls)
                print(f"  opens {opened} of 5 folders {sum(result.tokens):>6,} tokens  {result.text.strip()[:72]}")


if __name__ == "__main__":
    asyncio.run(main())
