"""Sam corrects the agent three times. Then the agent writes down what it has learned, as a skill."""

import asyncio
import shutil
from pathlib import Path

from google.adk.agents import Agent
from google.adk.skills import load_skill_from_dir
from google.adk.tools.skill_toolset import SkillToolset
from pydantic import BaseModel, Field

from scripts.helper import Chat, ask

LESSON = [
    "Give me a file name for the second version of the poster for the City Museum. Today is 14 January 2027.",
    "No. The date comes first, with the year, then the month, then the day. And no spaces, only hyphens.",
    "Better. But the customer comes before the thing. And the version is always two digits, like v02.",
    "Yes! And one more thing: never write final in a name. There is always one more version.",
]
TEST = "A file name for the third version of the flyer for the gallery Rosa, please. It's the final one! Today is 2 March 2027."


class NewSkill(BaseModel):
    name: str = Field(description="Small letters and hyphens, two or three words.")
    description: str = Field(description="What the skill does, and when to use it. With the words that people say.")
    instructions: str = Field(description="Markdown. Short numbered rules, and one good example. Only what a model can't know.")


def helper(**more):
    return Agent(name="helper", model="gemini-3.8-flash", instruction="You help the designers of Paper Boat. Answer in one line.", **more)


writer = Agent(name="writer", model="gemini-3.8-flash", output_schema=NewSkill,
               instruction="You read a conversation. Write down as a skill what the person had to correct, for the next time.")


async def main():
    print("before:", (await ask(helper(), TEST)).text.strip())
    chat, notes = Chat(helper()), []
    for sentence in LESSON:
        answer = (await chat.say(sentence)).text.strip()
        notes += [f"Sam: {sentence}", f"Agent: {answer}"]
        print("Sam:  ", sentence[:95], "\nagent:", answer[:95])
    new = NewSkill.model_validate_json((await ask(writer, "\n".join(notes))).text)
    folder = Path("out") / new.name
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    (folder / "SKILL.md").write_text(f'---\nname: {new.name}\ndescription: "{new.description}"\n---\n\n{new.instructions}\n')
    skill = load_skill_from_dir(folder)                       # ADK checks the file
    print("\na new folder:", folder)
    print("after: ", (await ask(helper(tools=[SkillToolset(skills=[skill])]), TEST)).text.strip())


if __name__ == "__main__":
    asyncio.run(main())
