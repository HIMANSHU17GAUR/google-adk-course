"""ADK's FallbackModel: when the first is full, ask the second."""

import asyncio
import collections
import logging

from google.adk.models import FallbackModel
from google.adk.models.llm_request import LlmRequest
from google.genai import errors
from small_model import SmallModel

GUESTS = 60
logging.disable(logging.WARNING)  # ADK warns at each change


async def guest(model):
    try:
        async for _ in model.generate_content_async(LlmRequest()):
            return "answered"
    except errors.ClientError:
        return "error 429"


async def main():
    first = SmallModel(model="first", places=10)
    second = SmallModel(model="second", places=30)
    both = FallbackModel(models=[first, second])
    print(f"{GUESTS} guests at once, two stand-in models")
    print("model             answered   error 429   calls")
    for name, model in (
        ("only the first", first),
        ("both", both),
    ):
        first.calls = second.calls = 0
        result = collections.Counter(
            await asyncio.gather(
                *(guest(model) for _ in range(GUESTS))
            )
        )
        calls = f"{first.calls} + {second.calls}"
        print(
            f"{name:<18}{result['answered']:>8}"
            f"{result['error 429']:>12}   {calls}"
        )


if __name__ == "__main__":
    asyncio.run(main())
