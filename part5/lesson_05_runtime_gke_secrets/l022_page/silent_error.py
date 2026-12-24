"""An error in the middle of an answer, before and after the repair.

  python silent_error.py

The page is the real one: app.py, chat.py and far_agent.py. Only
Google Cloud is a stand-in, so nothing leaves your laptop.
"""

import asyncio
import json
import logging
import os
from functools import partial
from types import SimpleNamespace as Thing

import agentplatform
import google.auth
import httpx
from google.adk.events import Event
from stand_in import app as stand_in


class FarAgent:
    """Plays the agent in Agent Runtime. It knows one empty chat."""

    async def async_list_sessions(self, user_id):
        return {"sessions": [{"id": "1"}]}


class ShortLog(logging.Handler):
    """The log of our page, in one line."""

    def emit(self, record):
        print(f"log: {record.getMessage()}: {record.exc_info[1]!r}")


async def show_status(reply):
    print("status:", reply.status_code)


async def ask_before(guest, content):
    """The old loop: it does not look for an error."""
    async with httpx.AsyncClient(timeout=60) as web:
        async with web.stream(
            "POST", far_agent.SAY + ":streamQuery?alt=sse"
        ) as reply:
            reply.raise_for_status()
            async for line in reply.aiter_lines():
                if line:  # one line is one event
                    yield Event.model_validate(json.loads(line))


async def main():
    said = page.Said(text="A room for two, please")
    for name, page.ask in (
        ("before", ask_before),
        ("repaired", far_agent.ask),
    ):
        print("---", name)
        async for message in page.answer("asha", said):
            print("guest gets:", message.strip()[6:])


# far_agent.py wants a project, a number, a badge and the network.
os.environ["GOOGLE_CLOUD_PROJECT"] = "my-project"
os.environ["STAYDESK_NUMBER"] = "1234567890"
runtimes = Thing(get=lambda name: FarAgent())
agentplatform.Client = lambda **settings: Thing(runtimes=runtimes)
badge = Thing(valid=True, token="made-up")
google.auth.default = lambda scopes: (badge, "my-project")
httpx.AsyncClient = partial(
    httpx.AsyncClient,
    transport=httpx.ASGITransport(app=stand_in),
    event_hooks={"response": [show_status]},
)

import app as page  # noqa: E402
import far_agent  # noqa: E402

if __name__ == "__main__":
    logging.getLogger().addHandler(ShortLog())
    asyncio.run(main())
