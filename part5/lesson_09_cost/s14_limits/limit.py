"""So much may one guest cost on one day. Then a person helps."""

import sqlite3
from datetime import date

from google.adk.models import LlmResponse
from google.adk.plugins.base_plugin import BasePlugin
from google.genai import types
from prices import PRICES, cents

SORRY = "That was a lot for one day! My colleagues help you now."
TABLE = """CREATE TABLE IF NOT EXISTS spent (
day TEXT, guest TEXT, cents REAL, PRIMARY KEY (day, guest))"""
# Look and take in one step, so nobody can come in between.
# SQLite and PostgreSQL both understand this form.
TAKE = """INSERT INTO spent VALUES (:day, :guest, :take)
ON CONFLICT (day, guest) DO UPDATE
SET cents = spent.cents + :take
WHERE spent.cents + :take <= :limit"""
CORRECT = """UPDATE spent SET cents = cents + :more
WHERE day = :day AND guest = :guest"""


class DailyLimit(BasePlugin):
    """take: put aside before a call. We learn the real price
    only after it. Then we correct the number."""

    def __init__(self, limit=5.0, take=1.0, file=":memory:"):
        super().__init__(name="daily_limit")
        self.limit, self.take = limit, take
        self.today = date.today
        self.db = sqlite3.connect(file, autocommit=True)
        self.db.execute(TABLE)

    def who(self, context):
        day = self.today().isoformat()
        return {"day": day, "guest": context.user_id}

    async def before_model_callback(
        self, *, callback_context, llm_request
    ):
        numbers = {"take": self.take, "limit": self.limit}
        row = self.db.execute(
            TAKE, self.who(callback_context) | numbers
        )
        if row.rowcount == 1:
            return None  # the model may answer
        part = types.Part(text=SORRY)
        return LlmResponse(
            content=types.Content(role="model", parts=[part])
        )

    async def after_model_callback(
        self, *, callback_context, llm_response
    ):
        used = llm_response.usage_metadata
        model = llm_response.model_version
        if llm_response.partial or not used:
            return
        if model not in PRICES:
            return  # the cent that we put aside stays there
        wrote = used.candidates_token_count or 0
        wrote += used.thoughts_token_count or 0
        price = cents(
            model,
            used.prompt_token_count,
            wrote,
            used.cached_content_token_count or 0,
        )
        numbers = {"more": price - self.take}
        self.db.execute(
            CORRECT, self.who(callback_context) | numbers
        )
