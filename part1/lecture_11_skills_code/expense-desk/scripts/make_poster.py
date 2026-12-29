"""A skill that gives back a file. The script draws, and ADK keeps the result."""

import asyncio
from pathlib import Path

from google.adk.agents import Agent
from google.adk.skills import load_skill_from_dir
from google.adk.tools.skill_toolset import SkillToolset

from agents.expense_desk.agent import code_room
from scripts.helper import Chat, short

poster = load_skill_from_dir(Path("more_skills/studio-poster"))
studio = Agent(
    name="studio", model="gemini-3.8-flash", instruction="You help the designers of Paper Boat.",
    tools=[SkillToolset(skills=[poster], code_executor=code_room(), save_output_artifacts=True)],
)

WISHES = [
    "A poster for the City Museum in Vienna, please. Old Ships, from 3 to 28 March.",
    "And one for the gallery Rosa in Porto. A Long Night With Jazz And Old Films. 9 April.",
    "Yes, your title is good.",
]


async def main():
    chat, seen = Chat(studio), {}
    for wish in WISHES:
        print("\nSam:  ", wish)
        result = await chat.say(wish)
        for call in result.calls:
            if call.name == "run_skill_script":
                print("starts:", " ".join(f"{k} {v}" for k, v in (call.args.get("args") or {}).items())
                      if isinstance(call.args.get("args"), dict) else call.args.get("args"))
        where = dict(app_name="paper_boat", user_id=chat.user, session_id=chat.session.id)
        for name in await chat.runner.artifact_service.list_artifact_keys(**where):
            file = await chat.runner.artifact_service.load_artifact(filename=name, **where)
            data = file.inline_data.data if file.inline_data else file.text.encode()
            if data not in seen.values():
                seen[f"poster_{len(seen) + 1}.svg"] = data
                Path("out").mkdir(exist_ok=True)
                Path("out", list(seen)[-1]).write_bytes(data)
                print("file:  ", list(seen)[-1], len(data), "bytes")
        print("agent: ", " ".join(result.text.split()))


if __name__ == "__main__":
    asyncio.run(main())
