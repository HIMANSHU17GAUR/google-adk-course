"""The BigQuery plugin with our filter. Nothing leaves the laptop.

We take the real plugin, and keep its rows in a list. Then we
look: in which columns does the address of the guest stand?
"""

import asyncio
import json
import logging
import sys
from types import SimpleNamespace

import desk
import google.adk.plugins.bigquery_agent_analytics_plugin as bq
from google.adk.apps import App
from google.adk.models import LlmRequest
from google.adk.runners import InMemoryRunner
from google.genai import types

sys.path.append("../s5_private")
from hide import hide  # noqa: E402

ASHA = "asha@example.com"


def clean(value, event_type=None):
    """Returns a clean copy. The model needs the real one."""
    for kind in (types.Content, LlmRequest):
        if isinstance(value, kind):
            data = clean(value.model_dump(mode="json"))
            return kind.model_validate_json(json.dumps(data))
    if isinstance(value, dict):
        return {key: clean(one) for key, one in value.items()}
    if isinstance(value, list):
        return [clean(one) for one in value]
    if value is None or isinstance(value, (int, float)):
        return value
    return hide(str(value))


SETTINGS = bq.BigQueryLoggerConfig(
    content_formatter=clean,
    enable_otel_correlation=True,
    flush_on_run_end=False,
)


class OnPaper(bq.BigQueryAgentAnalyticsPlugin):
    """The real plugin, but it writes into a list."""

    def __init__(self, config=None):
        super().__init__("no-project", "no_data", config=config)
        self.rows = []

    async def _ensure_started(self, **_):
        self.parser = bq.HybridContentParser(None, "", "")
        self._started = True
        return "ok"

    async def _get_loop_state(self, **_):
        return SimpleNamespace(batch_processor=self)

    async def append(self, row):
        self.rows.append(row)


def check_rooms(room_type: str, arrive: str, leave: str):
    """A broken tool, and its error names the guest."""
    raise ValueError(f"no booking for {ASHA}")


async def rows_for(user, plugin):
    """Asha asks once. Returns the rows of the plugin."""
    agent = desk.front_desk.model_copy(
        update={"tools": [check_rooms]}
    )
    app = App(name="staydesk", root_agent=agent, plugins=[plugin])
    runner = InMemoryRunner(app=app)
    chat = await runner.session_service.create_session(
        app_name="staydesk", user_id=user
    )
    words = f"I am {ASHA}. What does a room cost?"
    try:
        async for _ in runner.run_async(
            user_id=user,
            session_id=chat.id,
            new_message=types.UserContent(words),
        ):
            pass
    except ValueError:
        pass  # the tool is broken on purpose
    return plugin.rows


def count(user, plugin):
    """{column: how many rows have the address in it}"""
    rows = asyncio.run(rows_for(user, plugin))
    return {
        name: sum(ASHA in str(row[name]) for row in rows)
        for name in rows[0]
    }


if __name__ == "__main__":
    logging.disable(logging.CRITICAL)
    desk.model.speed = 20
    plain = count(ASHA, OnPaper())
    ours = count(ASHA, OnPaper(SETTINGS))
    last = OnPaper(SETTINGS)
    code = count("guest-7f3a", last)
    print("stand-in model; rows with the address of the guest")
    print("column         no filter  our filter  + a code as id")
    for name in plain:
        if plain[name]:
            print(
                f"{name:<15}{plain[name]:<11}{ours[name]:<12}"
                f"{code[name]}"
            )
    failed = last.get_drop_stats().get("formatter_failed", 0)
    print(f"rows: {len(last.rows)}, our filter failed: {failed}")
