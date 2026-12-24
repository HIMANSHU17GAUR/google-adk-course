"""A streamed answer comes in pieces. What does a meter count?

python streaming.py
"""

import asyncio

import desk
from google.adk.agents.run_config import RunConfig, StreamingMode
from google.adk.plugins.base_plugin import BasePlugin
from google.adk.utils.streaming_utils import (
    StreamingResponseAggregator,
)
from google.genai import types
from meter import Meter
from robot import FLASH, Robot, used

SSE = RunConfig(streaming_mode=StreamingMode.SSE)
WORDS = "We have two rooms for you.".split()


def piece(word, last):
    """One piece from the model. Only the last one of a stream
    has the token counts."""
    words = types.Content(
        role="model", parts=[types.Part(text=word + " ")]
    )
    return types.GenerateContentResponse(
        candidates=[types.Candidate(content=words)],
        usage_metadata=used(565, 130, 42) if last else None,
        model_version=FLASH,
    )


class Streamer(Robot):
    """Stand-in model. The helper of ADK that joins the pieces
    is the real one, the same as for Gemini."""

    async def generate_content_async(self, request, stream=False):
        joined = StreamingResponseAggregator()
        for word in WORDS:
            one = piece(word, last=word == WORDS[-1])
            async for response in joined.process_response(one):
                yield response  # partial=True
        yield joined.close()  # the whole answer, once more


class Careless(BasePlugin):
    """Counts every response that comes by."""

    responses = tokens = 0

    async def after_model_callback(
        self, *, callback_context, llm_response
    ):
        self.responses += 1
        if llm_response.usage_metadata:
            now = llm_response.usage_metadata.total_token_count
            self.tokens += now


async def main():
    desk.front_desk.model = Streamer()
    meter, careless = Meter(), Careless("careless")
    for plugin in (meter, careless):
        await desk.talk(plugin, "john", "garden", "Free?", SSE)
    right = meter.db.execute(
        "SELECT sum(input + thinking + answer) FROM usage"
    ).fetchone()[0]
    print("One streamed answer of a stand-in model, 6 pieces")
    count, wrong = careless.responses, careless.tokens
    print(f"responses that ADK shows us {count:>6}")
    print(f"skips the pieces            {right:>6,} tokens")
    print(f"counts every response       {wrong:>6,} tokens")


if __name__ == "__main__":
    asyncio.run(main())
