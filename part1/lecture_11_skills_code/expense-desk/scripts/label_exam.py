"""An exam for the labels: ten sentences of real people. Does the agent open the right folder first?"""

import asyncio
import sys

from google.adk.agents import Agent
from google.adk.skills import Frontmatter, Skill, load_skills_from_dir
from google.adk.tools.skill_toolset import SkillToolset

from agents.expense_desk.first import SKILLS
from scripts.helper import ask

SENTENCES = {
    "I paid 40 crowns for a coffee. How much is that?": "foreign-money",
    "The gallery still hasn't paid us.": "payment-reminder",
    "Lena's cousin starts on Monday. What do we need?": "new-colleague",
    "Is a beer in the hotel bar okay?": "travel-policy",
    "I'm back, my pocket is full of paper.": "expense-report",
    "Can I book first class to Berlin?": "travel-policy",
    "Who shows a new designer the studio?": "new-colleague",
    "Can you write to the museum, they are late with invoice 12?": "payment-reminder",
    "I left the bill in the taxi.": "travel-policy",
    "How do I get my money back from last week?": "expense-report",
}


TWIN = Skill(frontmatter=Frontmatter(name="travel-rules", description="Travel rules: hotels, food, taxis, trains, flights, "
                                     "lost receipts. Use it for every question about a business trip."),
             instructions="The rules of last year.")


async def main():
    skills = load_skills_from_dir(SKILLS) + ([TWIN] if "--twin" in sys.argv else [])
    agent = Agent(name="desk", model="gemini-3.5-flash-lite", instruction="You help the people of Paper Boat.",
                  tools=[SkillToolset(skills=skills)])
    right = 0
    for sentence, wanted in SENTENCES.items():
        calls = (await ask(agent, sentence)).calls
        first = next((call.args["skill_name"] for call in calls if call.name == "load_skill"), "nothing")
        right += first == wanted
        print(f"{'ok ' if first == wanted else 'BAD'} {sentence:60} {first}")
    print(right, "of", len(SENTENCES))


if __name__ == "__main__":
    asyncio.run(main())
