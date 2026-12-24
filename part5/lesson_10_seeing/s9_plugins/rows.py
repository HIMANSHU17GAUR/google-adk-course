"""Which rows does the BigQuery plugin write for one answer?

We take the real plugin, but we replace the two steps that need
the cloud. So it decides everything and it sends nothing.
"""

import asyncio
from collections import Counter

import desk
import google.auth
from google.adk.plugins.bigquery_agent_analytics_plugin import (
    BigQueryAgentAnalyticsPlugin,
)


class OnlyCount(BigQueryAgentAnalyticsPlugin):
    """Counts the events, and never opens a connection."""

    def __init__(self):
        super().__init__("no-project", "no_dataset")
        self.kinds = Counter()

    async def _ensure_started(self, **_):
        return "disabled"

    async def _log_event(self, event_type, *_, **__):
        self.kinds[event_type] += 1


def no_cloud(*_, **__):
    raise RuntimeError("somebody wants to go to the cloud")


def kinds_of(question):
    """{the kind of the event: how many rows}"""
    google.auth.default = no_cloud  # a second lock on the door
    desk.model.speed = 20
    plugin = OnlyCount()
    asyncio.run(desk.ask(question, plugin))
    return plugin.kinds


if __name__ == "__main__":
    kinds = kinds_of("What does a garden-double cost?")
    print("stand-in model; one answer, nothing is sent")
    for kind, rows in kinds.items():
        print(f"{rows:>3}  {kind}")
    print(f"{kinds.total():>3}  rows in the table")
