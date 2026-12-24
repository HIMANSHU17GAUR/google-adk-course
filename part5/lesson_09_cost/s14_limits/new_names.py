"""A robot writes 1,000 messages to Seaview. Then Asha writes one.

python new_names.py
"""

import asyncio

from google.adk import Agent, Runner
from google.adk.apps import App
from google.adk.models import BaseLlm, LlmResponse
from google.adk.sessions import InMemorySessionService
from google.genai import types
from hotel_limit import CALL_US, HotelLimit
from limit import DailyLimit

USED = types.GenerateContentResponseUsageMetadata(
    prompt_token_count=922,  # one real turn of our course
    thoughts_token_count=244,
    candidates_token_count=88,
)


class Robot(BaseLlm):
    model: str = "stand-in"
    calls: int = 0

    async def generate_content_async(self, request, stream=False):
        self.calls += 1
        part = types.Part(text="Of course.")
        yield LlmResponse(
            content=types.Content(role="model", parts=[part]),
            usage_metadata=USED,
            model_version="gemini-3.5-flash",
        )


async def ask(runner, guest, chat, hotel="seaview"):
    words = types.Content(role="user", parts=[types.Part(text="Hi")])
    async for event in runner.run_async(
        user_id=guest,
        session_id=chat,
        new_message=words,
        state_delta={"hotel": hotel},
    ):
        said = event.content.parts[0].text
    return said


async def evening(limits, new_names, messages=1_000):
    """How many answers for the robot, and what Asha reads."""
    model = Robot()
    desk = Agent(name="front_desk", model=model)
    runner = Runner(
        app=App(name="staydesk", root_agent=desk, plugins=limits),
        session_service=InMemorySessionService(),
        auto_create_session=True,
    )
    for n in range(messages):
        name = f"robot-{n}" if new_names else "robot"
        await ask(runner, name, f"chat-{n}")
    answers = model.calls
    said = await ask(runner, "asha", "chat-asha")
    return answers, "chat closed" if said == CALL_US else "answer"


async def main():
    print("A robot sends 1,000 messages. Then Asha writes one.")
    print("Stand-in model. Limits: guest 5 cents, hotel 100 cents")
    print("the robot has     limits             answers", end="")
    print("  cents  Asha gets")
    for new_names, order in (
        (True, [DailyLimit]),
        (True, [DailyLimit, HotelLimit]),
        (False, [DailyLimit, HotelLimit]),
        (False, [HotelLimit, DailyLimit]),
    ):
        limits = [kind() for kind in order]
        answers, said = await evening(limits, new_names)
        name = "1,000 names" if new_names else "one name"
        first = "guest" if order[0] is DailyLimit else "hotel"
        second = "hotel" if first == "guest" else "guest"
        text = first + (f", then {second}" if order[1:] else " only")
        print(f"{name:<18}{text:<19}{answers:>7,}", end="")
        print(f"{answers * 0.4371:>7.1f}  {said}")


if __name__ == "__main__":
    asyncio.run(main())
