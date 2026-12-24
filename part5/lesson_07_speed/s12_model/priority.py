"""Two ways to ask for priority. Which one arrives?

python priority.py
"""

import asyncio
import logging

from google.adk import Agent
from google.adk.agents.run_config import RunConfig
from google.adk.models import BaseLlm, LlmResponse
from google.adk.runners import InMemoryRunner
from google.genai import types

logging.getLogger("google_adk").setLevel(logging.ERROR)
HEADER = "X-Vertex-AI-LLM-Shared-Request-Type"

WAYS = {
    "service_tier": RunConfig(service_tier="priority"),
    "header": RunConfig(
        http_options=types.HttpOptions(
            headers={HEADER: "priority"}
        )
    ),
}


class Robot(BaseLlm):
    """A robot plays the model. It says what it was given."""

    model: str = "stand-in"

    async def generate_content_async(self, request, stream=False):
        options = request.config.http_options
        headers = (options and options.headers) or {}
        found = request.service_tier or headers.get(HEADER)
        part = types.Part(text=str(found or "nothing"))
        yield LlmResponse(
            content=types.Content(role="model", parts=[part])
        )


async def main():
    print("stand-in model; what arrives in the request?")
    desk = Agent(name="front_desk", model=Robot())
    runner = InMemoryRunner(agent=desk)
    for name, config in WAYS.items():
        chat = await runner.session_service.create_session(
            app_name=runner.app_name, user_id="guest"
        )
        async for event in runner.run_async(
            user_id="guest",
            session_id=chat.id,
            new_message=types.UserContent("Hi"),
            run_config=config,
        ):
            print(f"{name:<14}{event.content.parts[0].text}")


if __name__ == "__main__":
    asyncio.run(main())
