"""The same server, but a stand-in plays Gemini. No key, no cost.

uvicorn stand_in_app:app --port 8010

It knows only three answers. "book it" shows the two buttons.
"I need a person" writes a ticket. Everything else gets a slow
"Good morning", one word a second, so that you can watch it.
"""

import asyncio

from test_chat import WISH, calls, server, words  # isort:skip
from google.adk.models import BaseLlm
from staydesk.hotel_db import create


class SlowRobot(BaseLlm):
    model: str = "stand-in"

    async def generate_content_async(self, request, stream=False):
        said = request.contents[-1].parts[-1].text or ""
        if "book" in said:
            yield calls("booking", **WISH)
        elif "person" in said:
            yield calls("hand_over", reason="money", wish="help")
        else:
            for word in ("Good ", "morning"):
                await asyncio.sleep(1)
                yield words(word, partial=True)
            await asyncio.sleep(1)
            yield words("Good morning")


create("try.db").close()
server.root_agent.model = SlowRobot()
app = server.app
