"""Which events leave the server? A stand-in model, no cost."""

import asyncio
import json
import logging

logging.getLogger("google_adk").setLevel(logging.ERROR)

from test_chat import calls, server, words  # noqa: E402  isort:skip
from chat import for_the_guest, from_the_guest, parts_of  # noqa: E402
from google.adk.models import BaseLlm  # noqa: E402
from google.adk.runners import InMemoryRunner  # noqa: E402
from staydesk import answering as step  # noqa: E402
from staydesk.hotel_db import create  # noqa: E402

QUESTION = "Can I bring my dog?"


def by_hand(question, hotel):
    """One section, chosen by hand. So we need no search."""
    return {"seaview/pets": "Pets of up to 10 kg are welcome."}


class Desk(BaseLlm):
    """Plays our main agent: first the tool, then the answer."""

    model: str = "stand-in"

    async def generate_content_async(self, request, stream=False):
        if request.contents[-1].parts[-1].function_response:
            yield words("Yes, up ", partial=True)
            yield words("to 10 kg.", partial=True)
            yield words("Yes, up to 10 kg.")
        else:
            yield calls("answering", hotel="seaview", question=QUESTION)


class Reader(BaseLlm):
    """Plays the reader: it fills in the form."""

    model: str = "stand-in"

    async def generate_content_async(self, request, stream=False):
        yield words(
            json.dumps(
                {
                    "found": True,
                    "answer": "Up to 10 kg.",
                    "source": "seaview/pets",
                }
            )
        )


def name_of(event):
    """A few words for one event."""
    if not parts_of(event):
        return "output of a step"
    part = parts_of(event)[0]
    if part.function_call:
        return "call " + part.function_call.name
    if part.function_response:
        return "result of " + part.function_response.name
    if event.author == "reader":
        return "form: found, answer, ..."
    return ("piece: " if event.partial else "full text: ") + part.text


async def main():
    create("try.db").close()
    step.find = by_hand
    server.root_agent.model = Desk()
    for node in step.answering.graph.nodes:
        if node.name == "reader":
            node.model = Reader()
    runner = InMemoryRunner(
        agent=server.root_agent, app_name="staydesk"
    )
    chat = await runner.session_service.create_session(
        app_name="staydesk", user_id="guest"
    )
    print(f"{QUESTION}   left: the event   right: what the guest gets")
    number = 0
    async for event in runner.run_async(
        user_id="guest",
        session_id=chat.id,
        new_message=from_the_guest(QUESTION),
        run_config=server.LIVE,
    ):
        number += 1
        seen = [json.dumps(m) for m in for_the_guest(event)]
        print(
            f"{number} {event.author:<11}{name_of(event):<29}"
            f"{seen[0] if seen else '-'}"
        )


asyncio.run(main())
