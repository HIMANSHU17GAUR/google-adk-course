"""The desk asks a helper agent. Whose chat pays for it?

python helper.py
"""

import asyncio

import desk
from google.adk import Agent
from google.adk.models import BaseLlm
from google.adk.tools.agent_tool import AgentTool
from google.genai import types
from meter import Meter
from robot import answer, used


class Script(BaseLlm):
    """A stand-in model with a list of answers."""

    model: str = "stand-in"
    says: list

    async def generate_content_async(self, request, stream=False):
        yield answer(self.says.pop(0), used(400, 100, 30))


def text(words):
    return types.Part(text=words)


def two_agents():
    """A front desk with a reader as its tool."""
    reader = Agent(
        name="reader",
        description="Reads the hotel documents.",
        model=Script(says=[text("Dogs are welcome.")]),
    )
    call = types.FunctionCall(
        name="reader", args={"request": "Dogs?"}
    )
    plan = [types.Part(function_call=call), text("Yes!")]
    return Agent(
        name="front_desk",
        model=Script(says=plan),
        tools=[AgentTool(reader)],
    )


async def main():
    desk.front_desk = two_agents()
    meter = Meter()
    await desk.talk(meter, "asha", "seaview", "Is my dog ok?")
    print("Stand-in model: a front desk and a helper agent")
    for name in ("chat", "message", "guest"):
        different, calls = meter.db.execute(
            f"SELECT count(DISTINCT {name}), count(*) FROM usage"
        ).fetchone()
        print(f"{calls} calls, different {name}s: {different}")


if __name__ == "__main__":
    asyncio.run(main())
