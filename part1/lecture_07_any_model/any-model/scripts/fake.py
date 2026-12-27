"""A model that is not a model. For tests: free, fast, and always the same."""

import asyncio

from google.adk.models import BaseLlm, LlmResponse
from google.genai import types

from agents.help_desk.agent import root_agent
from scripts.helper import ask


class FakeModel(BaseLlm):
    model: str = "fake"
    answers: list[types.Part]

    async def generate_content_async(self, llm_request, stream=False):
        yield LlmResponse(content=types.ModelContent([self.answers.pop(0)]))


async def main():
    fake = FakeModel(answers=[
        types.Part.from_function_call(name="get_machine", args={"machine_id": "K-104"}),
        types.Part(text='{"next_step": "customer", "text": "Please fill the tank."}'),
    ])
    result = await ask(root_agent.clone(update={"model": fake}), "K-104 stopped.")
    assert result.tools == ["get_machine"]
    assert "fill the tank" in result.text
    print(f"okay, in {result.seconds:.3f} seconds, for 0 dollars")


asyncio.run(main())
