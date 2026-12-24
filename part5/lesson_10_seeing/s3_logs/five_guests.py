"""Five guests ask StayDesk. The logs go to a file.

python five_guests.py stand-in.jsonl
"""

import asyncio
import sys

import as_json
import desk
from google.adk.apps import App
from google.adk.runners import InMemoryRunner
from google.genai import types
from logbook import Logbook
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider

trace.set_tracer_provider(TracerProvider())
desk.model.speed = 10
GUESTS = {
    "asha@example.com": ["A double room?", "Can I bring my dog?"],
    "ravi@example.com": ["A room, please"],
    "lena@example.com": ["Can I bring a dog?", "And a room?"],
    "omar@example.com": ["I want to talk to a person"],
    "mina@example.com": ["Do you have a room?"],
}


async def talk(runner, guest, questions):
    chat = await runner.session_service.create_session(
        app_name="staydesk", user_id=guest
    )
    for question in questions:
        async for _ in runner.run_async(
            user_id=guest,
            session_id=chat.id,
            new_message=types.UserContent(question),
        ):
            pass


async def main():
    app = App(
        name="staydesk",
        root_agent=desk.front_desk,
        plugins=[Logbook()],
    )
    runner = InMemoryRunner(app=app)
    await asyncio.gather(
        *(talk(runner, *guest) for guest in GUESTS.items())
    )


if __name__ == "__main__":
    with open(sys.argv[1], "w") as paper:
        as_json.start(paper)
        asyncio.run(main())
    lines = open(sys.argv[1]).read().splitlines()
    print(f"stand-in model; 5 guests, {len(lines)} lines")
