"""The same agent, the same ticket, eight different models."""

import asyncio
import json

from agents.help_desk.agent import root_agent
from scripts.helper import ask

GOOGLE = ["gemini-3.5-flash-lite", "gemini-3.8-flash", "gemini-helium", "gemini-4-neon"]
OPEN = ["vertex_ai/google/gemma-4-26b-a4b-it-maas", "vertex_ai/openai/gpt-oss-120b-maas",
        "vertex_ai/deepseek-ai/deepseek-v4.1-flash-maas", "vertex_ai/zai-org/glm-5.2-maas"]
TICKET = "Hi, our machine K-104 stopped this morning. Do you have to send somebody?"


async def one(model: str):
    agent = root_agent.clone(update={"model": model})
    name = model.split("/")[-1]
    try:
        result = await ask(agent, TICKET)
        step = json.loads(result.text)["next_step"]
        return (f"{name:30} {step:11} {result.seconds:5.1f} s  tools {len(result.tools)}  "
                f"tokens {result.tokens_in:5} in {result.tokens_out:5} out")
    except Exception as error:
        return f"{name:30} {type(error).__name__}: {str(error)[:90]}"


async def main():
    for line in await asyncio.gather(*[one(model) for model in GOOGLE + OPEN]):
        print(line)


asyncio.run(main())
