"""A question that everybody asks gets a finished answer. python -m scripts.cache"""

import asyncio
import time

from google.adk.models import LlmResponse
from google.genai import types

from agents.front_desk.agent import root_agent
from scripts.ask import talk

ANSWERS = {  # written and checked by a person
    "when are you open": "We are open from Monday to Friday, from 8 to 12.",
    "where can i park": "There are four places behind the house.",
}


def finished_answers(callback_context, llm_request):
    question = "".join(
        part.text or "" for part in callback_context.user_content.parts
    ).lower()
    for words, answer in ANSWERS.items():
        if words in question and len(question) < 60:
            return LlmResponse(content=types.ModelContent(answer))


agent = root_agent.model_copy(update={"before_model_callback": finished_answers})


async def main():
    # The very first start takes a moment, so we don't count it.
    await talk(agent, "Where can I park?", quiet=True)
    for question in ("When are you open?", "Hello! When is my appointment?"):
        start = time.time()
        events = await talk(agent, question)
        tokens = sum(
            event.usage_metadata.total_token_count
            for event in events
            if event.usage_metadata
        )
        print(f"            {time.time() - start:.1f} seconds, {tokens} tokens")


if __name__ == "__main__":
    asyncio.run(main())
