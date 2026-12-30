"""The guest thinks for a moment. How long does the desk wait?"""

import asyncio
import sys

from google.adk.agents.run_config import RunConfig
from google.genai import types

from agents.night_desk.agent import root_agent
from scripts.phone import Phone, say


def patience(milliseconds: int) -> RunConfig:
    return RunConfig(realtime_input_config=types.RealtimeInputConfig(
        automatic_activity_detection=types.AutomaticActivityDetection(silence_duration_ms=milliseconds)))


async def main():
    for milliseconds in [int(number) for number in sys.argv[1:]] or [300, 2500]:
        print(f"--- After {milliseconds / 1000} seconds of silence, it's the turn of the desk.")
        phone = Phone(root_agent, config=patience(milliseconds))
        await phone.call(say("think"))
        phone.save(f"pause_{milliseconds}")


if __name__ == "__main__":
    asyncio.run(main())
