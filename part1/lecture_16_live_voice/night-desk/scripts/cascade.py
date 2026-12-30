"""Three models in a row: one listens, one thinks, one speaks."""

import asyncio

from google.adk.live import CascadeLive, GeminiSTT, GeminiTTS
from google.genai import types

from agents.night_desk.agent import root_agent
from scripts.phone import Phone, say

three = CascadeLive(
    stt=GeminiSTT(model="gemini-transcribe-live-1"),                              # ears
    model="gemini-3.8-flash",                                                       # head
    tts=GeminiTTS(model="gemini-3.8-flash-lite-tts", speech_config="Kore"),         # mouth
)
desk = root_agent.clone(update={
    "model": three,
    "generate_content_config": types.GenerateContentConfig(thinking_config=types.ThinkingConfig(thinking_level="LOW")),
})


async def main():
    phone = Phone(desk)
    await phone.call(say("breakfast"), say("coffee"))
    phone.save("cascade")


if __name__ == "__main__":
    asyncio.run(main())
