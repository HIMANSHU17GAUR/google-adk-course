"""Tuesday: a new program. Which questions are open? And Grace answers. uv run python -m scripts.tomorrow yes"""

import asyncio
import sys

from google.adk.sessions.sqlite_session_service import SqliteSessionService

from agents.invoices.graph import one_invoice
from scripts.helper import Desk


async def open_questions(sessions):
    """Every question that has no answer yet, in all conversations."""
    for short in (await sessions.list_sessions(app_name="invoices", user_id="office")).sessions:
        session = await sessions.get_session(app_name="invoices", user_id="office", session_id=short.id)
        answered = {reply.id for event in session.events for reply in event.get_function_responses()}
        for event in session.events:
            for call in event.get_function_calls():
                if call.name == "adk_request_input" and call.id not in answered:
                    yield session.id, call


async def main():
    sessions = SqliteSessionService("office.db")
    async for session_id, question in open_questions(sessions):
        print(f"open: {question.args['message']}")
        if len(sys.argv) > 1:
            desk = Desk(one_invoice, sessions, session_id, show=True)
            await desk.reply(question, {"yes": sys.argv[1] == "yes", "why": " ".join(sys.argv[2:])})


asyncio.run(main())
