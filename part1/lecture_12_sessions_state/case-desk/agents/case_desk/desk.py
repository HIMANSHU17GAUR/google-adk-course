"""The finished desk: the right conversation, one message at a time, and no card numbers."""

import asyncio
import time
from collections import defaultdict

from google.adk.apps import App
from google.adk.runners import Runner
from google.genai import types

from agents.case_desk.agent import root_agent
from agents.case_desk.careful import HideCards

APP, HOUR = "case_desk", 3600


class CaseDesk:
    def __init__(self, sessions, agent=root_agent):
        self.sessions = sessions
        self.runner = Runner(app=App(name=APP, root_agent=agent, plugins=[HideCards()]), session_service=sessions)
        self.locks = defaultdict(asyncio.Lock)

    async def conversation(self, customer: str) -> str:
        """Goes on with the last conversation, if it is not older than 12 hours."""
        old = (await self.sessions.list_sessions(app_name=APP, user_id=customer)).sessions
        last = max(old, key=lambda session: session.last_update_time, default=None)
        if last and time.time() - last.last_update_time < 12 * HOUR:
            return last.id
        return (await self.sessions.create_session(app_name=APP, user_id=customer)).id

    async def answer(self, customer: str, sentence: str) -> str:
        """The customer comes from the login, and never from the message."""
        async with self.locks[customer]:                          # one message at a time, for each customer
            number, text = await self.conversation(customer), ""
            async for event in self.runner.run_async(user_id=customer, session_id=number,
                                                     new_message=types.UserContent(sentence)):
                if event.is_final_response() and event.content:
                    text = "".join(part.text or "" for part in event.content.parts if not part.thought) or text
            return text.strip()

    async def forget(self, customer: str) -> int:
        """Deletes all conversations. The facts with user: need a second step, look at forget_me.py."""
        sessions = (await self.sessions.list_sessions(app_name=APP, user_id=customer)).sessions
        for session in sessions:
            await self.sessions.delete_session(app_name=APP, user_id=customer, session_id=session.id)
        return len(sessions)
