"""A stand-in model with few places. When it is full: 429."""

import asyncio
import random

from google.adk.models import BaseLlm, LlmResponse
from google.genai import errors, types

FULL = {
    "error": {
        "code": 429,
        "status": "RESOURCE_EXHAUSTED",
        "message": "Resource exhausted. Please try again later.",
    }
}


class SmallModel(BaseLlm):
    """Works on 10 calls at a time, and refuses all others."""

    model: str = "small-model"
    places: int = 10
    seconds: float = 0.4  # for one answer
    inside: int = 0
    calls: int = 0

    async def generate_content_async(self, request, stream=False):
        self.calls += 1
        await asyncio.sleep(0.02)  # the way to the model
        if self.inside >= self.places:
            raise errors.ClientError(429, FULL)
        self.inside += 1
        try:
            wait = self.seconds * random.uniform(0.8, 1.2)
            await asyncio.sleep(wait)
            part = types.Part(text="Yes, we have a free room.")
            yield LlmResponse(
                content=types.Content(role="model", parts=[part])
            )
        finally:
            self.inside -= 1
