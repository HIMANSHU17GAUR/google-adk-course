"""Somebody makes it expensive on purpose: python -m scripts.limits nothing | limits"""

import asyncio
import sys
from collections import Counter

from google.adk.plugins import BasePlugin
from google.genai import types

from agents.front_desk.agent import root_agent
from scripts.ask import talk

LONGEST = 2_000  # letters in one message
MOST = 3  # messages of one patient, in real life for example 30 in one hour


class Limits(BasePlugin):
    """Nobody can send us a whole book, and nobody can write all night."""

    messages = Counter()

    async def on_user_message_callback(self, *, invocation_context, user_message):
        text = "".join(part.text or "" for part in user_message.parts)
        if len(text) > LONGEST:
            return types.UserContent(text[:LONGEST] + " [the rest was cut off]")

    async def before_run_callback(self, *, invocation_context):
        who = invocation_context.session.state["patient"]
        self.messages[who] += 1
        if self.messages[who] > MOST:
            return types.ModelContent("That's enough for today. Please call us.")


async def main(way: str):
    plugins = [Limits(name="limits")] if way == "limits" else []
    book = "Please read my story. " + "It was a dark night in the little town. " * 8_000
    events = await talk(root_agent, book, plugins=plugins, quiet=True)
    used = [one.usage_metadata.total_token_count for one in events if one.usage_metadata]
    print(f"{way:<8} one message with a whole book: {sum(used):>7,} tokens")
    if way == "limits":
        await talk(root_agent, *["When is my appointment?"] * 3, plugins=plugins)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "nothing"))
