"""The helper that shortens long chats is a model call, too.
Does our meter see it?

python hidden.py
"""

import asyncio

from desk import front_desk
from google.adk.apps import App
from google.adk.apps.app import EventsCompactionConfig
from google.adk.apps.llm_event_summarizer import (
    LlmEventSummarizer,
)
from google.adk.runners import InMemoryRunner
from google.genai import types
from meter import Meter
from robot import Robot, answer, used


class Writer(Robot):
    """Stand-in: writes the summary. These counts are examples."""

    async def generate_content_async(self, request, stream=False):
        part = types.Part(text="The guest asked about rooms.")
        yield answer(part, used(3000, 130, 300))


async def main():
    meter = Meter()
    shorter = EventsCompactionConfig(
        summarizer=LlmEventSummarizer(llm=Writer()),
        compaction_interval=1,  # after every message
        overlap_size=0,
    )
    app = App(
        name="staydesk",
        root_agent=front_desk,
        plugins=[meter],
        events_compaction_config=shorter,
    )
    runner = InMemoryRunner(app=app)
    says = "Is a family room free tonight?"
    await runner.run_debug(says, session_id="c", quiet=True)
    chat = await runner.session_service.get_session(
        app_name="staydesk",
        user_id="debug_user_id",
        session_id="c",
    )
    counts = [e.usage_metadata for e in chat.events]
    everything = sum(u.total_token_count for u in counts if u)
    seen = meter.db.execute(
        "SELECT sum(input + thinking + answer) FROM usage"
    ).fetchone()[0]
    print("One message and one summary, stand-in model")
    print(f"tokens in our table          {seen:>6,}")
    print(f"tokens in the saved chat     {everything:>6,}")


asyncio.run(main())
