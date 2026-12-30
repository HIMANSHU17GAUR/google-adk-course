"""The night desk passes the guest on to the restaurant. One call, two voices."""

import asyncio

from google.adk import Agent
from google.adk.models import Gemini
from google.genai import types

from agents.night_desk.agent import LIVE_MODEL, root_agent
from scripts.phone import Phone, say


def voice(name: str) -> Gemini:
    return Gemini(model=LIVE_MODEL, speech_config=types.SpeechConfig(
        voice_config=types.VoiceConfig(prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=name))))


def book_table(day: str, time: str, people: int, name: str, terrace: bool) -> str:
    """Books a table in the restaurant."""
    return f"Table for {people}, {day} at {time}, {'terrace' if terrace else 'inside'}, name {name}."


restaurant = Agent(
    name="restaurant", model=voice("Charon"), tools=[book_table],
    description="Books tables in the restaurant of the hotel.",
    instruction="""You are the restaurant of the Hotel Seagull. A guest was just passed on to you.
    You need: day, time, people, name, and inside or terrace. Ask only for what's missing, one question at a time.""")

desk = Agent(
    name="night_desk", model=voice("Kore"), tools=root_agent.tools, sub_agents=[restaurant],
    instruction=root_agent.instruction + "\n    Pass questions about a table on to the restaurant, without a long goodbye.")


async def main():
    phone = Phone(desk)
    await phone.call(say("table"), say("terrace"))
    phone.save("two_desks")


if __name__ == "__main__":
    asyncio.run(main())
