"""One unclear word in the rules. The agent reads, and reads again, and every reading costs tokens."""

import asyncio

from google.adk.agents import Agent
from google.adk.skills import load_skill_from_dir
from google.adk.tools.skill_toolset import SkillToolset

from agents.expense_desk.first import SKILLS
from scripts.helper import ask

CLEAR = load_skill_from_dir(SKILLS / "travel-policy")
UNCLEAR = CLEAR.model_copy(deep=True)
pages = UNCLEAR.resources.references
pages["transport.md"] = pages["transport.md"].split("6. Parking")[0] + "6. Fines and parking tickets are private.\n"


async def main():
    for title, skill in (("Fines and parking tickets are private.", UNCLEAR),
                         ("Parking: yes, the fee. A fine is private.", CLEAR)):
        agent = Agent(name="desk", model="gemini-3.8-flash", tools=[SkillToolset(skills=[skill])],
                      instruction="You help the people of Paper Boat. Answer in one short sentence.")
        print(f"\n{title}")
        for result in await asyncio.gather(*(ask(agent, "I lost my parking ticket from Vienna, 18 euros. Do I get "
                                                        "the money back?") for _ in range(5))):
            print(f"  {len(result.tokens):>2} requests {sum(result.tokens):>7,} tokens  {result.text.strip()[:84]}")


if __name__ == "__main__":
    asyncio.run(main())
