"""A busy hour, compressed: many customers, a few at a time.

    python load.py     # events stream to BigQuery
"""
import asyncio
import os
import random

from google.adk.runners import InMemoryRunner
from google.genai import types

from support.agent import app

QUESTIONS = [
    "Where is my TV? Order A-2002.",
    "My kettle from order A-1001 arrived broken. Refund it.",
    "My headphones from order B-3003 are faulty. "
    "Refund them.",
    "What is the status of order Z-9999?",
    "How many days do I have to return something?",
    "The microwave from order D-5005 stopped working. "
    "I want my money back.",
    "Refund my blender, order C-4004.",
    "What warranty do electronics have?",
]
CUSTOMERS = int(os.environ.get("CUSTOMERS", "20"))
AT_ONCE = 4


async def customer(runner, n, gate):
    async with gate:
        question = random.choice(QUESTIONS)
        session = await runner.session_service.create_session(
            app_name=app.name, user_id=f"c{n}")
        message = types.Content(
            role="user", parts=[types.Part(text=question)])
        async for _ in runner.run_async(
                user_id=f"c{n}", session_id=session.id,
                new_message=message):
            pass
        print(f"customer {n:>2} done: {question[:40]}")


async def main():
    runner = InMemoryRunner(app=app)
    gate = asyncio.Semaphore(AT_ONCE)
    await asyncio.gather(*(customer(runner, n, gate)
                           for n in range(1, CUSTOMERS + 1)))


async def run():
    await main()
    await app.plugins[0].shutdown()    # write the last events


asyncio.run(run())
