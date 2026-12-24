"""What does a call limit do? A stand-in model that never stops."""
import asyncio

from google.adk.agents import Agent, RunConfig
from google.adk.models import BaseLlm, LlmResponse
from google.adk.runners import InMemoryRunner
from google.genai import types


class NeverStops(BaseLlm):
    """No Gemini here: it always wants to use the tool again."""
    calls: int = 0

    async def generate_content_async(self, request, stream=False):
        self.calls += 1
        call = types.FunctionCall(name="check_rooms", args={})
        yield LlmResponse(content=types.Content(
            role="model", parts=[types.Part(function_call=call)]))


def check_rooms() -> dict:
    """Free rooms tonight."""
    return {"free": 1}


async def main():
    model = NeverStops(model="stand-in")
    agent = Agent(name="staydesk", model=model,
                  tools=[check_rooms])
    runner = InMemoryRunner(agent=agent)
    limit = RunConfig(max_llm_calls=10)
    try:
        await runner.run_debug("Is a room free?",
                               run_config=limit, quiet=True)
    except Exception as error:
        print(type(error).__name__)
        print(error)
    print("model calls:", model.calls)

asyncio.run(main())
