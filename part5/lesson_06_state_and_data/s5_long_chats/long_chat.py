"""A guest talks and talks. How much does the model get to read?

python long_chat.py
"""

import asyncio

from google.adk import Agent, Runner
from google.adk.apps import App
from google.adk.sessions import InMemorySessionService
from google.genai import types

from ways import Meter, ways

QUESTION = "And what does the double room cost in the next week?"
ANSWER = "In that week it costs 6,500 rupees a night. " * 4
SUMMARY = "The guest asked for prices of the double room. " * 10
TURNS = 200


async def talk(model, options, run_config):
    """200 questions in one chat."""
    desk = Agent(name="front_desk", model=model)
    runner = Runner(
        app=App(name="staydesk", root_agent=desk, **options),
        session_service=InMemorySessionService(),
        auto_create_session=True,
    )
    part = types.Part(text=QUESTION)
    for _ in range(TURNS):
        async for _ in runner.run_async(
            user_id="asha",
            session_id="chat-1",
            new_message=types.Content(role="user", parts=[part]),
            run_config=run_config,
        ):
            pass


async def main():
    print(
        "Messages in one request (a stand-in model counts them)"
    )
    print(
        f"{'':18}turn 10  turn 50  turn 200  input tokens in all"
    )
    for number in range(5):
        desk, writer = Meter(reply=ANSWER), Meter(reply=SUMMARY)
        name, options, run_config = ways(writer)[number]
        await talk(desk, options, run_config)
        ten, fifty, last = (
            desk.sizes[n - 1][0] for n in (10, 50, 200)
        )
        tokens = sum(
            size[1] for size in desk.sizes + writer.sizes
        )
        print(f"{name:18}{ten:7}{fifty:9}{last:10}{tokens:21,}")
        if writer.sizes:
            print(f"{'':18}+ {len(writer.sizes)} summaries")


asyncio.run(main())
