"""The model is ill for 15 seconds. Guests come all the time."""

import asyncio
import logging
import time

from breaker import SORRY, Breaker
from google.adk import Agent, Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from ill_model import IllModel

logging.disable(logging.ERROR)  # we count the errors ourselves
SECONDS = 25
EVERY = 0.25  # a new guest four times in a second


async def guest(runner, name):
    """How did it end, and how long did the guest wait?"""
    start, ended = time.perf_counter(), "error page"
    hello = types.Content(
        role="user", parts=[types.Part(text="Is a room free?")]
    )
    try:
        async for event in runner.run_async(
            user_id=name, session_id=name, new_message=hello
        ):
            text = event.content.parts[0].text
            ended = "sorry" if text == SORRY else "answer"
    except Exception:
        pass
    return ended, time.perf_counter() - start


async def evening(plugins):
    model = IllModel(start=time.perf_counter())
    runner = Runner(
        app_name="staydesk",
        agent=Agent(name="front_desk", model=model),
        session_service=InMemorySessionService(),
        plugins=plugins,
        auto_create_session=True,
    )
    guests = []
    for number in range(int(SECONDS / EVERY)):
        guests.append(
            asyncio.create_task(guest(runner, f"guest{number}"))
        )
        await asyncio.sleep(EVERY)
    return await asyncio.gather(*guests), model.calls_while_ill


async def main():
    both = await asyncio.gather(evening([]), evening([Breaker()]))
    print("100 guests, the stand-in model is ill for 15 seconds")
    print("                              no breaker     breaker")
    (before, calls1), (after, calls2) = both
    for name in ("answer", "sorry", "error page"):
        a, b = (
            sum(e == name for e, _ in r) for r in (before, after)
        )
        print(f"guests with: {name:<16}{a:>11}{b:>12}")
    waits = [
        [w for e, w in r if e != "answer"]
        for r in (before, after)
    ]
    a, b = (sum(w) for w in waits)
    print(f"seconds waited for nothing   {a:>11.0f}{b:>12.0f}")
    print(
        f"calls to the ill model       {calls1:>11}{calls2:>12}"
    )


if __name__ == "__main__":
    asyncio.run(main())
