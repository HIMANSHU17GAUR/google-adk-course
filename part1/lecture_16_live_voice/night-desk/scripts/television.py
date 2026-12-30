"""A television is on in the room of the guest. When does a sentence end?"""

import asyncio

from google.adk.agents.run_config import RunConfig
from google.genai import types

from agents.night_desk.agent import root_agent
from scripts.phone import Phone, say

BUTTON = RunConfig(realtime_input_config=types.RealtimeInputConfig(
    automatic_activity_detection=types.AutomaticActivityDetection(disabled=True)))


async def main():
    for name, settings in ("listens to everything", {}), ("push to talk", {"config": BUTTON, "button": True}):
        print(f"--- {name}")
        phone = Phone(root_agent, background="tv", **settings)
        try:
            async with asyncio.timeout(40):
                await phone.call(say("breakfast"))
        except TimeoutError:
            print("        40 seconds, and no answer. The guest hangs up.")
        phone.save("tv_" + name.split()[0])


if __name__ == "__main__":
    asyncio.run(main())
