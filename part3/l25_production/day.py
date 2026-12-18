"""A day in production: customers chat, some leave feedback.

    python day.py
Sessions go to prod_sessions.db, like a real deployment
(adk web --session_service_uri sqlite:///prod_sessions.db).
Thumbs up or down go to feedback.jsonl, as the chat UI would.
"""
import asyncio
import json
from pathlib import Path

from google.adk.runners import Runner
from google.adk.sessions.sqlite_session_service import (
    SqliteSessionService)
from google.genai import types

from support.agent import root_agent

# question, and the feedback this customer leaves (or None)
DAY = [
    ("Where is my TV? Order A-2002.", "up"),
    ("My kettle from order A-1001 arrived broken. Refund it.",
     "up"),
    ("How many days do I have to return something?", None),
    ("Is delivery free if I spend more than Rs 500?", None),
    ("My kettle from order A-1001 arrived broken. Can I get "
     "a new one instead of a refund?", "down"),
    ("How do I claim the warranty on my microwave, "
     "order D-5005?", None),
    ("Can you make my TV, order A-2002, arrive tomorrow?",
     "down"),
    ("What is the status of order Z-9999?", None),
]


async def main():
    service = SqliteSessionService("prod_sessions.db")
    runner = Runner(app_name="support", agent=root_agent,
                    session_service=service)
    feedback = Path("feedback.jsonl").open("a")
    for n, (question, rating) in enumerate(DAY, start=1):
        session = await service.create_session(
            app_name="support", user_id=f"customer{n}")
        message = types.Content(
            role="user", parts=[types.Part(text=question)])
        async for _ in runner.run_async(
                user_id=f"customer{n}", session_id=session.id,
                new_message=message):
            pass
        if rating:
            line = {"session_id": session.id, "rating": rating}
            feedback.write(json.dumps(line) + "\n")
        print(f"customer {n} done" + (f", rated {rating}"
                                      if rating else ""))


asyncio.run(main())
