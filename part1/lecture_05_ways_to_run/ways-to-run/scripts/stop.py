"""A stop button: the run ends early, and nothing that is saved gets lost."""

import asyncio
import time

from dotenv import load_dotenv
from google.adk.runners import InMemoryRunner
from google.genai import types

from agents.stuck_agent.agent import root_agent

load_dotenv()
MESSAGE = types.Content(role="user", parts=[types.Part(text="Where is parcel A100?")])


async def main():
    runner = InMemoryRunner(agent=root_agent)
    runner.auto_create_session = True
    stop = asyncio.Event()
    asyncio.get_running_loop().call_later(6, stop.set)  # the stop button, after 6 s

    start, count = time.time(), 0
    async for event in runner.run_async(
        user_id="anna", session_id="s1", new_message=MESSAGE, abort_signal=stop
    ):
        count += 1
        print(f"{time.time() - start:4.1f} s  event {count}  {event.author}")
    print(f"Stopped after {time.time() - start:.1f} s, without an error.")

    session = await runner.session_service.get_session(
        app_name=runner.app_name, user_id="anna", session_id="s1"
    )
    print("Events that are still saved:", len(session.events))
    last = session.events[-1]
    print("The last one:", last.error_code, "|", last.error_message)


asyncio.run(main())
