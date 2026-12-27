"""Curly brackets in an instruction: what does ADK replace?"""

import asyncio

from google.adk.agents import Agent

from scripts.helper import MODEL, ask


def show(callback_context, llm_request):
    print(llm_request.config.system_instruction.split("\n\nYou are an agent")[0], "\n")


TEXT = """City: {city}
Example: {"total": 84.0}
Two brackets: {{city}}
Two words: {the city}"""


async def main():
    normal = Agent(name="a", model=MODEL, instruction=TEXT, before_model_callback=show)
    await ask(normal, "Hi", state={"city": "Leeds"})
    print("--- from a function")
    free = Agent(
        name="b", model=MODEL, instruction=lambda context: TEXT, before_model_callback=show
    )
    await ask(free, "Hi", state={"city": "Leeds"})


asyncio.run(main())
