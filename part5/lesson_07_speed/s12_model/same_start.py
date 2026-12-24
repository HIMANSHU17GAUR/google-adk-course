"""Two requests: how much is the same, from the first letter?

python same_start.py
"""

import asyncio
import logging
import os
from os.path import commonprefix

os.environ.setdefault("GOOGLE_API_KEY", "nobody-is-called")

from google.adk import Agent
from google.adk.models import BaseLlm, LlmResponse
from google.adk.runners import InMemoryRunner
from google.genai import types
from staydesk.agent import root_agent

logging.getLogger("google_adk").setLevel(logging.ERROR)
RULES = root_agent.instruction  # the real rules of StayDesk
NOTES = "\nIt is {clock}. The guest is Asha."
VERSIONS = {
    "notes, then rules": {"instruction": NOTES + RULES},
    "rules, then notes": {"instruction": RULES + NOTES},
    "static_instruction": {
        "static_instruction": RULES,
        "instruction": NOTES,
    },
}


class Reader(BaseLlm):
    """A robot plays the model. It keeps what it was given."""

    model: str = "stand-in"
    got: list

    async def generate_content_async(self, request, stream=False):
        texts = [request.config.system_instruction]
        for content in request.contents:
            texts += [part.text for part in content.parts]
        self.got.append("\n".join(texts))
        part = types.Part(text="Yes, parking is free for guests.")
        yield LlmResponse(
            content=types.Content(role="model", parts=[part])
        )


async def one_chat(words):
    """Asha asks 40 questions, one in every minute."""
    robot = Reader(got=[])
    desk = Agent(name="front_desk", model=robot, **words)
    runner = InMemoryRunner(agent=desk)
    chat = await runner.session_service.create_session(
        app_name=runner.app_name, user_id="asha"
    )
    for minute in range(40):
        async for _ in runner.run_async(
            user_id="asha",
            session_id=chat.id,
            new_message=types.UserContent("Is parking free?"),
            state_delta={"clock": f"18:{minute:02}:05"},
        ):
            pass
    return robot.got


async def main():
    print("stand-in model; questions 39 and 40 of one chat")
    print("version               same start   characters in all")
    for name, words in VERSIONS.items():
        before, last = (await one_chat(words))[-2:]
        same = len(commonprefix([before, last]))
        print(f"{name:<22}{same:>10,}{len(last):>20,}")


if __name__ == "__main__":
    asyncio.run(main())
