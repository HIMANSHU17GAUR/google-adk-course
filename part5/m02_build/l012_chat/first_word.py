"""How long does the guest look at an empty page?"""

import asyncio
import logging
import os
import time

os.environ["STAYDESK_DB"] = "try.db"
logging.getLogger("google_adk").setLevel(logging.ERROR)

from chat import for_the_guest, from_the_guest  # noqa: E402
from google.adk.runners import InMemoryRunner  # noqa: E402
from app import LIVE  # noqa: E402
from staydesk.agent import root_agent  # noqa: E402
from staydesk.hotel_db import create  # noqa: E402

QUESTIONS = [
    "Hello! What can you do for me?",
    "Can I bring my dog to Seaview?",
    "What does a garden-double cost from 8 to 10 January?",
]


async def measure(question):
    """Seconds until: a sign of life, the first word, the end."""
    runner = InMemoryRunner(agent=root_agent, app_name="staydesk")
    chat = await runner.session_service.create_session(
        app_name="staydesk", user_id="guest"
    )
    start, seen = time.perf_counter(), {}
    async for event in runner.run_async(
        user_id="guest",
        session_id=chat.id,
        new_message=from_the_guest(question),
        run_config=LIVE,
    ):
        for message in for_the_guest(event):
            passed = time.perf_counter() - start
            seen.setdefault("sign", passed)
            if "add" in message:
                seen.setdefault("word", passed)
            seen["end"] = passed
    return seen


async def main():
    create("try.db").close()
    print(f"{'seconds until':<54}{'sign':>6}{'word':>6}{'end':>6}")
    for question in QUESTIONS:
        s = await measure(question)
        print(
            f"{question:<54}{s['sign']:>6.1f}"
            f"{s['word']:>6.1f}{s['end']:>6.1f}",
            flush=True,
        )


asyncio.run(main())
