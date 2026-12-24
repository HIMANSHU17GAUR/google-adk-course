"""A plugin that writes down every model call and its price."""

import sqlite3

from google.adk.plugins.base_plugin import BasePlugin
from prices import PRICES, cents

TABLE = """CREATE TABLE IF NOT EXISTS usage (
at TEXT DEFAULT CURRENT_TIMESTAMP, chat TEXT, guest TEXT,
hotel TEXT, feature TEXT, model TEXT, input INT, cached INT,
thinking INT, answer INT, cents REAL, message TEXT)"""
LINE = """INSERT INTO usage (chat, guest, hotel, feature, model,
input, cached, thinking, answer, cents, message)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"""


def feature_of(state, content):
    """The last tool of a message tells us what it is about."""
    for part in (content and content.parts) or []:
        if part.function_call:
            state["temp:feature"] = part.function_call.name
    return state.get("temp:feature", "talk")


class Meter(BasePlugin):
    def __init__(self, file=":memory:"):
        super().__init__(name="meter")
        self.db = sqlite3.connect(file, autocommit=True)
        self.db.execute(TABLE)

    async def after_model_callback(
        self, *, callback_context, llm_response
    ):
        used = llm_response.usage_metadata
        if llm_response.partial or not used:
            return  # a piece of a stream: only the end counts
        run, state = callback_context, callback_context.state
        ids = run.session.id, run.invocation_id
        # A helper agent gets its own chat id, but also our
        # "temp:" state. So its calls stay with the right chat.
        chat = state.setdefault("temp:chat", ids[0])
        message = state.setdefault("temp:message", ids[1])
        feature = feature_of(state, llm_response.content)
        model = llm_response.model_version  # who really answered
        read = used.prompt_token_count or 0
        cached = used.cached_content_token_count or 0
        thought = used.thoughts_token_count or 0
        said = used.candidates_token_count or 0
        price = None  # an unknown price is not zero!
        if model in PRICES:
            price = cents(model, read, thought + said, cached)
        self.db.execute(
            LINE,
            [chat, run.user_id, state.get("hotel"), feature]
            + [model, read, cached, thought, said, price]
            + [message],
        )
