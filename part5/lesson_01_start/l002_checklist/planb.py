"""Plan B: the model is broken. What does the guest read?"""
import asyncio
import sys

from google.adk.agents import Agent
from google.adk.models import BaseLlm, LlmResponse
from google.adk.runners import InMemoryRunner
from google.genai import types

SORRY = ("I cannot answer right now. Please call the front desk. "
         "They can see if your booking worked.")


class Broken(BaseLlm):
    async def generate_content_async(self, request, stream=False):
        raise ConnectionError("model not reachable")
        yield


def plan_b(callback_context, llm_request, error):
    part = types.Part(text=SORRY)
    return LlmResponse(content=types.Content(role="model", parts=[part]))


async def main():
    agent = Agent(name="staydesk", model=Broken(model="stand-in"),
                  on_model_error_callback=plan_b if "b" in sys.argv else None)
    runner = InMemoryRunner(agent=agent)
    try:
        await runner.run_debug("Is a room free?")
    except Exception as error:
        print("the guest gets:", type(error).__name__, error)

asyncio.run(main())
