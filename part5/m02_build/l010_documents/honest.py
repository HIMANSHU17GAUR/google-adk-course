"""Is the source right? And does it admit what it does not know?"""

import asyncio
import json

from desk import typed
from google.adk.runners import InMemoryRunner
from measure import QUESTIONS
from staydesk.answering import answering

NOT_THERE = [
    ("seaview", "Is there a gym?"),
    ("seaview", "How far is the beach?"),
    ("garden", "Do you have a lift?"),
    ("garden", "Can I pay with Bitcoin?"),
    ("seaview", "Do you rent bicycles?"),
    ("garden", "Is there a doctor in the hotel?"),
    ("seaview", "Do you have rooms with a balcony?"),
    ("garden", "Can I book a massage?"),
]


async def ask(hotel, question):
    """Runs only the workflow, and returns its last output."""
    runner = InMemoryRunner(agent=answering, app_name="staydesk")
    chat = await runner.session_service.create_session(
        app_name="staydesk", user_id="guest"
    )
    result = None
    async for event in runner.run_async(
        user_id="guest",
        session_id=chat.id,
        new_message=typed(
            json.dumps({"hotel": hotel, "question": question})
        ),
    ):
        if (
            isinstance(event.output, dict)
            and "answer" in event.output
        ):
            result = event.output
    return result


async def main():
    right = 0
    for question, key in QUESTIONS:
        result = await ask(key.split("/")[0], question)
        good = result.get("source") == key
        right += good
        print(
            "ok " if good else "?? ",
            question,
            "->",
            result.get("source"),
            flush=True,
        )
    honest = 0
    for hotel, question in NOT_THERE:
        result = await ask(hotel, question)
        honest += result["answer"] is None
        print(
            "ok " if result["answer"] is None else "?? ",
            question,
            "->",
            result["answer"] or "not in the documents",
            flush=True,
        )
    print(
        f"\nright source {right} of {len(QUESTIONS)},"
        f" honest {honest} of {len(NOT_THERE)}"
    )


asyncio.run(main())
