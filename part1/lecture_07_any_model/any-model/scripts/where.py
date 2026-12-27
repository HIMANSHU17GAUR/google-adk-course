"""The same model in different places. Where may the data go?"""

import asyncio

from google.adk.agents import Agent
from google.adk.models import Gemini

from scripts.helper import ask

MODELS = ["gemini-3.8-flash", "gemini-helium", "gemini-3.8-flash-max"]
PLACES = ["global", "eu", "us", "europe-west4"]


async def one(model, place):
    llm = Gemini(model=model, client_kwargs={"location": place})
    try:
        await ask(Agent(name="test", model=llm), "Say hello in one word.")
        return "yes"
    except Exception as error:
        return f"no, {getattr(error, 'code', type(error).__name__)}"


async def main():
    print(f"{'':24}" + "".join(f"{place:14}" for place in PLACES))
    for model in MODELS:
        answers = await asyncio.gather(*[one(model, place) for place in PLACES])
        print(f"{model:24}" + "".join(f"{answer:14}" for answer in answers))


asyncio.run(main())
