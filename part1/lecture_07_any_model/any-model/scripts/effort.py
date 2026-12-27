"""How long may an open model think? The setting has another name there."""

import asyncio

from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm

from scripts.helper import ask

GPT_OSS = "vertex_ai/openai/gpt-oss-120b-maas"
QUESTION = """A technician starts in Leeds at 8:00. She needs 45 minutes for each repair and
20 minutes between two customers. Lunch is from 12:00 to 12:30.
She must be finished at 16:00. How many repairs can she do?"""


async def main():
    warm_up = Agent(name="warm_up", model=LiteLlm(model=GPT_OSS))
    await ask(warm_up, "Hello")
    for effort in ("low", "medium", "high"):
        agent = Agent(
            name="planner",
            model=LiteLlm(model=GPT_OSS, reasoning_effort=effort),
            instruction="Answer with the number first, then one short sentence.",
        )
        results = await asyncio.gather(*[ask(agent, QUESTION) for _ in range(3)])
        for result in results:
            print(f"{effort:7} {result.seconds:5.1f} s  {result.tokens_out:5} tokens  {result.text[:48]}")


asyncio.run(main())
