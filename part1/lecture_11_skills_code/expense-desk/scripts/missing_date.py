"""Our skill wants a date in each letter. Sam forgets to say it. What does the model do?"""

import asyncio

from google.adk.skills import load_skill_from_dir
from google.adk.tools.skill_toolset import SkillToolset

from agents.expense_desk.first import SKILLS
from scripts.helper import ask
from scripts.letter import desk

QUESTION = "Gallery Rosa hasn't paid invoice 2044, 640 euros. It's 10 days late. Write the letter."
ONE_MORE = "\nIf one of them is missing, don't write the letter yet. Ask for it."


async def main():
    for name, more in {"our skill": "", "with one more sentence": ONE_MORE}.items():
        skill = load_skill_from_dir(SKILLS / "payment-reminder")
        skill.instructions += more
        print("\n---", name)
        for result in await asyncio.gather(*(ask(desk([SkillToolset(skills=[skill])]), QUESTION) for _ in range(4))):
            line = next(line for line in result.text.splitlines() if "2044" in line or "date" in line.lower())
            print("*", line[:210])


if __name__ == "__main__":
    asyncio.run(main())
