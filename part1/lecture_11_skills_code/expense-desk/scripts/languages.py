"""The skill is written in English. Do people have to ask in English, too?"""

import asyncio

from google.adk.agents import Agent
from google.adk.skills import load_skill_from_dir
from google.adk.tools.skill_toolset import SkillToolset

from agents.expense_desk.first import SKILLS
from scripts.helper import ask, short

skills = [load_skill_from_dir(file.parent) for file in sorted(SKILLS.glob("*/SKILL.md"))]
agent = Agent(name="desk", model="gemini-3.5-flash-lite", tools=[SkillToolset(skills=skills)],
              instruction="You help the people of Paper Boat. Answer in one short sentence, "
                          "in the language of the question.")
QUESTIONS = {
    "English": "I land at 11 in the evening. May I take a taxi?",
    "Portuguese": "Chego às 23 horas. Posso apanhar um táxi?",
    "German": "Ich lande um 23 Uhr. Darf ich ein Taxi nehmen?",
    "Hindi": "मैं रात 11 बजे पहुँचूँगा। क्या मैं टैक्सी ले सकता हूँ?",
    "Hinglish": "Bhai, main raat 11 baje land karunga. Taxi le sakta hoon kya?",
}


async def main():
    results = await asyncio.gather(*(ask(agent, question) for question in QUESTIONS.values()))
    for (language, question), result in zip(QUESTIONS.items(), results):
        opened = [short(call) for call in result.calls if call.name != "list_skills"]
        print(f"\n{language}: {question}")
        print("  opens: ", ", ".join(opened) or "nothing")
        print("  answer:", result.text.strip()[:190])


if __name__ == "__main__":
    asyncio.run(main())
