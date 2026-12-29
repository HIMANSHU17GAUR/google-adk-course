"""One script in a skill, with two kinds of error messages. What does the agent do with each one?"""

import asyncio

from google.adk.agents import Agent
from google.adk.skills import load_skill_from_dir
from google.adk.tools.skill_toolset import SkillToolset

from agents.expense_desk.first import SKILLS
from agents.expense_desk.room import code_room
from scripts.helper import ask

FRIENDLY = load_skill_from_dir(SKILLS / "foreign-money")
CRYPTIC = FRIENDLY.model_copy(deep=True)
script = CRYPTIC.resources.scripts["to_euro.py"]        # the same script, without the friendly sentence
start, rest = script.src.split("rate = RATES.get")
script.src = start + "rate = RATES[args.month][args.currency]\n\neuros" + rest.split("\neuros")[1]


async def main():
    for title, skill in (("CRYPTIC", CRYPTIC), ("FRIENDLY", FRIENDLY)):
        agent = Agent(name="desk", model="gemini-3.8-flash", instruction="Answer in one short sentence.",
                      tools=[SkillToolset(skills=[skill], code_executor=code_room())])
        for _ in range(3):
            result = await ask(agent, "My hotel in London was 240 pounds, in March 2026. How many euros?")
            runs = [call for call in result.calls if call.name == "run_skill_script"]
            print(f"{title}: {len(runs)} runs. {result.text.strip()[:170]}")


if __name__ == "__main__":
    asyncio.run(main())
