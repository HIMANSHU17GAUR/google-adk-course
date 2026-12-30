"""Nora speaks English, and the guest hears Hindi. The model translates while she is still speaking."""

import asyncio

from google.adk import Agent
from google.adk.agents.run_config import RunConfig
from google.genai import types

from scripts.phone import Phone, say

interpreter = Agent(name="interpreter", model="gemini-4-live-translate")


async def main():
    phone = Phone(interpreter, config=RunConfig(translation_config=types.TranslationConfig(target_language_code="hi")))
    try:
        async with asyncio.timeout(14):
            await phone.call(say("nora_speaks"))
    except TimeoutError:
        pass
    for who, words in ("Nora", "input_transcription"), ("the guest hears", "output_transcription"):
        print(f"{who}: " + "".join(getattr(event, words).text or "" for event in phone.events if getattr(event, words)))
    phone.save("translate")


if __name__ == "__main__":
    asyncio.run(main())
