"""A whole summer in one conversation. Five ways to handle it, and the same exam for all."""

import asyncio
import re
import sys

from google.adk.agents import Agent
from google.adk.apps.app import EventsCompactionConfig
from google.adk.apps.llm_event_summarizer import LlmEventSummarizer
from google.adk.models import Gemini
from google.adk.plugins.context_filter_plugin import ContextFilterPlugin

from scripts.helper import Shop
from scripts.summer import EXAM, SUMMER

PROMPT = """Write the notes of this garden diary again, as short as possible, but complete. Keep every number, date, name,
order number, price and measure, also from the old notes. Keep what must never happen. Leave out greetings and advice.

{conversation_history}"""
SMALL = Gemini(model="gemini-3.5-flash-lite")


def summary(prompt: str | None = None) -> EventsCompactionConfig:
    """After each 5 questions, the old pages become a summary."""
    return EventsCompactionConfig(compaction_interval=5, overlap_size=1, summarizer=LlmEventSummarizer(SMALL, prompt))


WAYS = {"everything": {}, "the last 5": {"plugins": [ContextFilterPlugin(num_invocations_to_keep=5)]},
        "summary": {"events_compaction_config": summary()}, "own summary": {"events_compaction_config": summary(PROMPT)},
        "by size": {"events_compaction_config": EventsCompactionConfig(
            token_threshold=1500, event_retention_size=6, summarizer=LlmEventSummarizer(SMALL, PROMPT))}}


async def one(name: str) -> tuple[list[bool], int, int]:
    agent = Agent(name="diary", model="gemini-3.5-flash-lite", instruction="You are the garden helper of a small shop. "
                  "Give practical advice in four or five sentences. Never invent facts.")
    shop, tokens = Shop(agent, **WAYS[name]), []
    for sentence in SUMMER:
        tokens.append(sum((await shop.say("nora", "summer", sentence)).tokens))
    good = [bool(re.search(answer, (await shop.say("nora", "summer", question)).text, re.S)) for question, answer in EXAM]
    events = (await shop.session("nora", "summer")).events
    summaries = sum(e.usage_metadata.total_token_count for e in events if e.actions.compaction and e.usage_metadata)
    return good, sum(tokens) + summaries, tokens[-1]


async def main():
    names = sys.argv[1:] or list(WAYS)
    exams, tokens, last = zip(*await asyncio.gather(*(one(name) for name in names)))

    def line(title: str, cells) -> None:
        print(f"{title[:44]:<46}" + "".join(f"{cell:>13}" for cell in cells))

    line("", names)
    for n, (question, _) in enumerate(EXAM):
        line(question, ["yes" if exam[n] else "NO" for exam in exams])
    print()
    line("right answers", [f"{sum(exam)} of {len(EXAM)}" for exam in exams])
    line("tokens in the whole summer", [f"{number:,}" for number in tokens])
    line("tokens for the last question of the summer", [f"{number:,}" for number in last])


if __name__ == "__main__":
    asyncio.run(main())
