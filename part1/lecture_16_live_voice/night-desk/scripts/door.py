"""A tool that watches the camera at the front door, and only says something when it changes."""

import asyncio
from pathlib import Path
from typing import AsyncGenerator

from google import genai
from google.adk import Agent
from google.adk.agents.live_request_queue import LiveRequestQueue
from google.genai import types

from agents.night_desk.agent import LIVE_MODEL, root_agent
from scripts.phone import Phone, say

QUESTION = "How many people stand at the door? Answer with one number only."


async def watch_door(input_stream: LiveRequestQueue) -> AsyncGenerator[str, None]:
    """Watches the camera at the front door, and reports each change. Call it only once."""
    client, before = genai.Client(), None
    while True:
        picture = None
        while input_stream._queue.qsize():                   # take only the newest picture
            packet = await input_stream.get()
            if packet.blob and packet.blob.mime_type == "image/jpeg":
                picture = packet.blob
        if picture:
            part = types.Part.from_bytes(data=picture.data, mime_type="image/jpeg")
            answer = await client.aio.models.generate_content(model="gemini-3.5-flash-lite", contents=[part, QUESTION])
            now = answer.text.strip()
            if now != before:
                before = now
                yield f"People at the front door now: {now}."
        await asyncio.sleep(1)


def stop_streaming(function_name: str):
    """Stops a tool that reports again and again."""


desk = Agent(name="night_desk", model=LIVE_MODEL, tools=[watch_door, stop_streaming],
             instruction=root_agent.instruction + "\n    Nora is the owner. Tell her each report about the door in one short sentence.")


async def camera(phone: Phone):
    """One picture per second. The people come after 14 seconds, and after 26 seconds."""
    for second in range(38):
        name = "door_empty" if second < 14 else "door_one" if second < 26 else "door_two"
        phone.queue.send_realtime(types.Blob(mime_type="image/jpeg", data=Path(f"data/{name}.jpg").read_bytes()))
        await asyncio.sleep(1)


async def main():
    phone = Phone(desk)
    try:
        async with asyncio.timeout(40):
            await asyncio.gather(phone.call(say("watch_door"), wait_at_end=30), camera(phone))
    except TimeoutError:
        pass
    phone.save("door")


if __name__ == "__main__":
    asyncio.run(main())
