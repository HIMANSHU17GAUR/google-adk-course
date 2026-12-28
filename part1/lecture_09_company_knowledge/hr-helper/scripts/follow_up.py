"""The second question of a conversation is often half a question. What does the search get?"""

import asyncio

from google.adk.runners import InMemoryRunner
from google.genai import types

from scripts import helper  # noqa: F401  (switches off the warnings)
from scripts.ask_handbook import agent

TALK = ["My kid has a fever. Can I stay at home?",
        "And do I get money for it?",
        "What do you need from me?",
        "OK. And if I get it, too? When must I call?"]


async def main():
    runner = InMemoryRunner(agent=agent, app_name="hr")
    session = await runner.session_service.create_session(app_name="hr", user_id="tom")
    for question in TALK:
        print("\nTom:   ", question)
        async for event in runner.run_async(user_id="tom", session_id=session.id,
                                            new_message=types.UserContent(question)):
            for call in event.get_function_calls():
                print("search:", call.args["question"])
            if event.is_final_response():
                print("HR:    ", event.content.parts[-1].text.strip().replace("\n", " "))


asyncio.run(main())
