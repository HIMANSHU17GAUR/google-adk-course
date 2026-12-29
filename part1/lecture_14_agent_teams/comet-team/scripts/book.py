"""The visitor book: which desk has how many visitors, and what does each desk cost?"""

import asyncio
from collections import Counter, defaultdict

from google.adk.plugins.base_plugin import BasePlugin

from agents.comet.team import front_desk
from scripts.helper import Talk
from scripts.messages import MESSAGES


class Book(BasePlugin):
    """Writes one line for each agent: visitors, requests, tokens."""

    def __init__(self):
        super().__init__("book")
        self.desks = defaultdict(Counter)

    async def before_agent_callback(self, *, agent, callback_context):
        self.desks[agent.name]["visitors"] += 1

    async def after_model_callback(self, *, callback_context, llm_response):
        if llm_response.usage_metadata:
            self.desks[callback_context.agent_name].update(requests=1, tokens=llm_response.usage_metadata.total_token_count)


async def main():
    book = Book()
    await asyncio.gather(*(Talk(front_desk, plugins=[book]).say(message) for message, _ in MESSAGES))
    everything = sum(desk["tokens"] for desk in book.desks.values())
    print(f"{'desk':<12}{'visitors':>9}{'requests':>10}{'tokens':>9}{'share':>8}")
    for name, desk in sorted(book.desks.items(), key=lambda row: -row[1]["tokens"]):
        print(f"{name:<12}{desk['visitors']:>9}{desk['requests']:>10}{desk['tokens']:>9,}{desk['tokens'] / everything:>8.0%}")


if __name__ == "__main__":
    asyncio.run(main())
