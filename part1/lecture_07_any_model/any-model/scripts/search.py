"""google_search lives inside Gemini. What happens with another model?"""

import asyncio

from google.adk.agents import Agent
from google.adk.tools import google_search

from scripts.helper import ask


async def main():
    for model in ("gemini-3.8-flash", "vertex_ai/openai/gpt-oss-120b-maas"):
        agent = Agent(name="news", model=model, tools=[google_search],
                      instruction="Search the web. Answer in one sentence.")
        try:
            text = (await ask(agent, "What is the newest version of Python 3.14?")).text
        except Exception as error:
            text = f"{type(error).__name__}: {error}"
        print(f"{model.split('/')[-1]:20} {' '.join(text.split())[:170]}")


asyncio.run(main())
