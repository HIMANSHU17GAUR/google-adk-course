"""What does the guest read, and when? before | after"""

import asyncio
import sys
import time

from desks import ASKED, LIVE, app
from google.adk.runners import InMemoryRunner
from google.genai import types
from hotel import hotel, index

NAMES = {"before": "before", "after": "+ no second agent"}
BUSY = {
    "my_bookings": "Looking at your booking ...",
    "answering": "Reading our hotel documents ...",
}


async def watch(version, show):
    runner = InMemoryRunner(app=app(version))
    await runner.session_service.create_session(
        app_name="desk", user_id="guest", session_id="chat"
    )
    show("the page shows three dots")
    said = ""
    async for event in runner.run_async(
        user_id="guest",
        session_id="chat",
        new_message=types.UserContent(ASKED),
        run_config=LIVE,
    ):
        for call in event.get_function_calls():
            show(BUSY[call.name])
        ours = event.author == "front_desk"  # not the reader
        if event.partial and ours and not said:
            said = event.content.parts[0].text.strip()
            show(f"the first word: {said}")
    show("the full answer")


async def main(version):
    async with hotel():
        index(wanted=version == "after")
        await watch(NAMES["after"], lambda text: None)  # warm up
        print(f"{version}, with the stand-in model, seconds")
        start = time.perf_counter()

        def show(text):
            print(f"{time.perf_counter() - start:5.1f}  {text}")

        await watch(NAMES[version], show)


asyncio.run(main(sys.argv[1]))
