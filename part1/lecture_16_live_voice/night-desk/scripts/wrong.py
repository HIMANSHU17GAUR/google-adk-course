"""Three mistakes, and what they look like."""

import asyncio

from google.adk import Agent
from google.adk.agents.run_config import RunConfig
from google.adk.runners import InMemoryRunner

from agents.night_desk.agent import LIVE_MODEL
from scripts.phone import Phone, say


async def normal_model_on_the_phone():
    await Phone(Agent(name="desk", model="gemini-3.8-flash"), quiet=True).call(say("breakfast"))


async def live_model_in_a_chat():
    await InMemoryRunner(agent=Agent(name="desk", model=LIVE_MODEL)).run_debug("When is breakfast?", quiet=True)


async def text_instead_of_sound():
    await Phone(Agent(name="desk", model=LIVE_MODEL), quiet=True, config=RunConfig(response_modalities=["TEXT"])).call(say("breakfast"))


async def main():
    for mistake in normal_model_on_the_phone, live_model_in_a_chat, text_instead_of_sound:
        try:
            await mistake()
        except Exception as error:
            print(f"--- {mistake.__name__}\n{type(error).__name__}: {str(error).split('; [')[0]}\n")


if __name__ == "__main__":
    asyncio.run(main())
