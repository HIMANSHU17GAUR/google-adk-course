"""A stand-in model that is ill for some seconds."""

import asyncio
import time

from google.adk.models import BaseLlm, LlmResponse
from google.genai import errors, types

DOWN = {"error": {"code": 503, "status": "UNAVAILABLE"}}


class IllModel(BaseLlm):
    """Healthy: answers after 0.3 s. Ill: an error after 3 s."""

    model: str = "ill-model"
    ill: tuple = (5, 20)  # from second 5 to second 20
    start: float = 0
    calls_while_ill: int = 0

    async def generate_content_async(self, request, stream=False):
        now = time.perf_counter() - self.start
        if self.ill[0] <= now < self.ill[1]:
            self.calls_while_ill += 1
            await asyncio.sleep(3)
            raise errors.ServerError(503, DOWN)
        await asyncio.sleep(0.3)
        part = types.Part(text="Yes, we have a free room.")
        yield LlmResponse(
            content=types.Content(role="model", parts=[part])
        )
