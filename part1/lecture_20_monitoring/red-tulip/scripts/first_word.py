"""When does the customer see the first word? python -m scripts.first_word "..." """

import asyncio
import sys
import time

from google.adk.agents.run_config import RunConfig, StreamingMode
from google.genai import types

from scripts.ask import runner


async def one(mode: StreamingMode):
    run = runner()
    session = await run.session_service.create_session(app_name="red_tulip", user_id="guest")
    start, first = time.perf_counter(), None
    async for event in run.run_async(
        user_id="guest",
        session_id=session.id,
        new_message=types.UserContent(sys.argv[1]),
        run_config=RunConfig(streaming_mode=mode),
    ):
        if first is None and event.content and any(p.text for p in event.content.parts or []):
            first = time.perf_counter() - start
    return first, time.perf_counter() - start


async def main():
    print(f"{'':<14}{'first word':>12}{'all of it':>12}")
    for mode in (StreamingMode.NONE, StreamingMode.SSE):
        rounds = [await one(mode) for _ in range(3)]
        first, whole = (sorted(x)[1] for x in zip(*rounds))  # the one in the middle
        print(f"{'in one piece' if mode == StreamingMode.NONE else 'word by word':<14}{first:>10.1f} s{whole:>10.1f} s")


asyncio.run(main())
