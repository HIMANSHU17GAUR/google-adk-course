"""The rules are in a saved file. Somebody changes the file, the agent stays."""

import asyncio

from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner
from google.genai import types

from scripts.helper import MODEL

agent = Agent(
    name="return_desk",
    model=MODEL,
    instruction="""Answer in one short sentence. Use only these rules:
{artifact.user:rules.txt}""",
)
VERSIONS = ["Returns: 30 days, with the receipt.",
            "Returns: 60 days in December and January, with the receipt."]


async def main():
    runner = InMemoryRunner(agent=agent, app_name="shop")
    who = dict(app_name="shop", user_id="anna")
    for rules in VERSIONS:
        session = await runner.session_service.create_session(**who)
        number = await runner.artifact_service.save_artifact(
            **who, session_id=session.id, filename="user:rules.txt",
            artifact=types.Part.from_text(text=rules))
        print(f"\nversion {number}: {rules}")
        question = types.UserContent("I bought a lamp 45 days ago, on 10 December. Can I bring it back?")
        async for event in runner.run_async(
                user_id="anna", session_id=session.id, new_message=question):
            if event.is_final_response():
                print("Answer:", event.content.parts[0].text.strip())


asyncio.run(main())
