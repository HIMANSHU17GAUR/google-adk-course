"""Five ways to treat a long chat, and a robot that measures."""

from google.adk.agents.run_config import RunConfig
from google.adk.apps.app import EventsCompactionConfig
from google.adk.apps.llm_event_summarizer import (
    LlmEventSummarizer,
)
from google.adk.plugins.context_filter_plugin import (
    ContextFilterPlugin,
)
from google.adk.sessions.base_session_service import (
    GetSessionConfig,
)

from robot import Robot, says


class Meter(Robot):
    """Writes down how much it was given, each time."""

    reply: str
    sizes: list = []

    async def generate_content_async(self, request, stream=False):
        texts = [
            part.text or ""
            for content in request.contents
            for part in content.parts
        ]
        letters = sum(len(text) for text in texts)
        # A rule of thumb: 4 letters are about one token.
        self.sizes.append((len(texts), letters // 4))
        yield says(self.reply)


def ways(writer):
    """Name, options for the App, options for each run."""
    by_turns = EventsCompactionConfig(
        summarizer=LlmEventSummarizer(llm=writer),
        compaction_interval=10,  # after 10 new turns
        overlap_size=2,  # and read 2 older turns again
    )
    by_size = EventsCompactionConfig(
        summarizer=LlmEventSummarizer(llm=writer),
        token_threshold=2000,  # when a request is this big
        event_retention_size=20,  # the last 20 stay as they are
    )
    keep_10 = ContextFilterPlugin(num_invocations_to_keep=10)
    last_20 = GetSessionConfig(num_recent_events=20)
    return [
        ("send everything", {}, None),
        (
            "load 20 events",
            {},
            RunConfig(get_session_config=last_20),
        ),
        ("filter: 10 turns", {"plugins": [keep_10]}, None),
        ("summary by turns", compact(by_turns), None),
        ("summary by size", compact(by_size), None),
    ]


def compact(config):
    return {"events_compaction_config": config}
