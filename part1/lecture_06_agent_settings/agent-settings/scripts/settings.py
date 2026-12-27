"""Settings for the model: length, stop words, labels."""

import asyncio

from google.adk.agents import Agent
from google.genai import types

from scripts.helper import MODEL, ask

Config = types.GenerateContentConfig
QUESTION = "Write five tips for a clean invoice, as a numbered list."
CASES = {
    "nothing set": Config(),
    "max_output_tokens=300": Config(max_output_tokens=300),
    "max_output_tokens=300, little thinking": Config(
        max_output_tokens=300,
        thinking_config=types.ThinkingConfig(thinking_level="LOW"),
    ),
    "stop_sequences=['3.']": Config(stop_sequences=["3."]),
}


async def main():
    for name, config in CASES.items():
        agent = Agent(name="writer", model=MODEL, generate_content_config=config)
        answer, session = await ask(agent, QUESTION)
        last = session.events[-1]
        usage = last.usage_metadata
        print(f"{name}\n   ended: {last.finish_reason.name}, thinking: "
              f"{usage.thoughts_token_count or 0}, answer: {usage.candidates_token_count or 0}"
              f" tokens\n   ...{' '.join(answer.split())[-60:]}")


asyncio.run(main())
