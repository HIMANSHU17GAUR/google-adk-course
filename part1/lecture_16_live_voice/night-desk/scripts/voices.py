"""The same desk with other voices, and a guest who speaks Hindi."""

import asyncio
import sys

from google.adk.agents.run_config import RunConfig
from google.genai import types

from agents.night_desk.agent import root_agent
from scripts.phone import Phone, say


def voice(name: str) -> RunConfig:
    return RunConfig(speech_config=types.SpeechConfig(voice_config=types.VoiceConfig(
        prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=name))))


async def main():
    for name, guest in ("Kore", "breakfast"), ("Puck", "breakfast"), ("Charon", "breakfast"), ("Kore", "hindi"):
        if sys.argv[1:] and guest not in sys.argv[1:]:
            continue
        print(f"--- {name}")
        phone = Phone(root_agent, config=voice(name))
        await phone.call(say(guest))
        phone.save(f"voice_{name}_{guest}")


if __name__ == "__main__":
    asyncio.run(main())
