"""The nightly job: many customer mails, five at the same time."""

import asyncio
import csv
import sys
import time

from dotenv import load_dotenv
from google.adk.agents.run_config import RunConfig
from google.adk.runners import InMemoryRunner
from google.genai import types

from agents.parcel_agent.agent import root_agent

load_dotenv()
runner = InMemoryRunner(agent=root_agent)
runner.auto_create_session = True


async def answer(mail: dict, gate: asyncio.Semaphore) -> dict:
    message = types.Content(role="user", parts=[types.Part(text=mail["text"])])
    async with gate:
        for attempt in (1, 2, 3):
            text, tokens = "", 0
            try:
                async with asyncio.timeout(60):
                    async for event in runner.run_async(
                        user_id=mail["customer"],
                        session_id=f"{mail['id']}-{attempt}",
                        new_message=message,
                        run_config=RunConfig(max_llm_calls=6),
                    ):
                        if event.usage_metadata:
                            tokens += event.usage_metadata.total_token_count
                        if event.is_final_response():
                            text = event.content.parts[-1].text
                return {**mail, "answer": text, "tokens": tokens, "result": "ok"}
            except Exception as error:
                print(mail["id"], "attempt", attempt, type(error).__name__)
                await asyncio.sleep(2**attempt)
    return {**mail, "answer": "", "tokens": 0, "result": "for a person"}


async def main(at_once: int):
    mails = list(csv.DictReader(open("data/mails.csv")))
    start, gate = time.time(), asyncio.Semaphore(at_once)
    rows = await asyncio.gather(*[answer(mail, gate) for mail in mails])
    with open("answers.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    good = sum(row["result"] == "ok" for row in rows)
    print(f"{at_once} at the same time: {good} of {len(rows)} mails answered")
    print(f"{time.time() - start:.0f} seconds, {sum(r['tokens'] for r in rows)} tokens")


asyncio.run(main(int(sys.argv[1])))
