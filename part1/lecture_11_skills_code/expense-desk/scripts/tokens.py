"""The same rules, two ways: everything in the instruction, or as skills. How much does the model read?"""

import asyncio

from google.adk.agents import Agent
from google.adk.skills import Frontmatter, Skill, load_skill_from_dir
from google.adk.tools.skill_toolset import SkillToolset

from agents.expense_desk.first import SKILLS
from scripts.helper import ask

START = "You help the people of Paper Boat. Answer in at most three short sentences."
QUESTIONS = ("Hello!", "I land at 11 in the evening. May I take a taxi?")
FOLDERS = sorted(file.parent for file in SKILLS.glob("*/SKILL.md"))
OURS = [load_skill_from_dir(folder) for folder in FOLDERS]
OUR_TEXT = "\n\n".join(file.read_text() for folder in FOLDERS for file in sorted(folder.rglob("*.md")))

# Forty more topics, about two pages each. The text is only a filler, we just want to count.
PAGE = "\n".join(f"{n}. If this happens, ask the person who is responsible, and write it down." for n in range(1, 61))
MORE = [Skill(frontmatter=Frontmatter(name=f"topic-{n}", description=f"The rules of Paper Boat for topic number {n}."),
              instructions=PAGE) for n in range(1, 41)]


async def compare(title, text, skills):
    print(title)
    one_text = Agent(name="one_text", model="gemini-3.8-flash", instruction=START + "\n\n" + text)
    as_skills = Agent(name="as_skills", model="gemini-3.8-flash", instruction=START, tools=[SkillToolset(skills=skills)])
    for question in QUESTIONS:
        for agent in (one_text, as_skills):
            tokens = (await ask(agent, question)).tokens
            print(f"  {question[:16]:16}  {agent.name:9}  {len(tokens)} requests  {sum(tokens):>7,} tokens")


async def main():
    await compare("5 topics", OUR_TEXT, OURS)
    await compare("\n45 topics", "\n\n".join([OUR_TEXT] + [f"# Topic {n}\n{PAGE}" for n in range(1, 41)]), OURS + MORE)


if __name__ == "__main__":
    asyncio.run(main())
