"""The model decides about tools. But we can set the limits: AUTO, NONE and ANY."""

import asyncio

from google.adk.agents import Agent
from google.genai import types

from scripts.first_tool import get_order
from scripts.helper import ask


def config(mode: str) -> types.GenerateContentConfig:
    return types.GenerateContentConfig(tool_config=types.ToolConfig(
        function_calling_config=types.FunctionCallingConfig(mode=mode)))


async def main():
    for mode in ("AUTO", "NONE", "ANY"):
        agent = Agent(name="shop", model="gemini-3.5-flash-lite", tools=[get_order],
                      instruction="You help customers of a shop. Max 15 words.",
                      generate_content_config=config(mode))
        for question in ("Where is A-1043?", "Good morning!"):
            try:
                result = await ask(agent, question)
                text = f"{len(result.calls)} tool calls  {result.text.strip()[:75]}"
            except Exception as error:
                text = f"{type(error).__name__}"
            print(f"{mode:5} {question:18} {text}")


asyncio.run(main())
