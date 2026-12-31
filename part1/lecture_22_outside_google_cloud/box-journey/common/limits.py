"""A limit for each person and each day. The counter is in the database, so all copies see it."""

import datetime

from google.adk.models import LlmResponse
from google.adk.plugins.base_plugin import BasePlugin
from google.genai import types
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

TABLE = "CREATE TABLE IF NOT EXISTS day_count (person TEXT, day TEXT, n INTEGER, PRIMARY KEY (person, day))"
ADD = """INSERT INTO day_count VALUES (:person, :day, 1)
ON CONFLICT (person, day) DO UPDATE SET n = day_count.n + 1 RETURNING n"""


class DailyLimit(BasePlugin):
    def __init__(self, database: str, calls: int):
        super().__init__(name="daily_limit")
        self.engine, self.calls = create_async_engine(database), calls

    async def prepare(self):
        async with self.engine.begin() as db:
            await db.execute(text(TABLE))

    async def before_model_callback(self, *, callback_context, llm_request):
        who = {"person": callback_context.user_id, "day": datetime.date.today().isoformat()}
        async with self.engine.begin() as db:
            n = (await db.execute(text(ADD), who)).scalar_one()  # count and read in one step
        if n > self.calls:
            words = "That's enough for today. Please come back tomorrow, or write to help@bluebasket.example."
            return LlmResponse(content=types.Content(role="model", parts=[types.Part(text=words)]))
