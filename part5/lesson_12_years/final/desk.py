"""Runs one guest conversation and notes who does what."""

import logging
import os

os.environ.setdefault("STAYDESK_DB", "try.db")
logging.getLogger("google_adk").setLevel(logging.ERROR)

from google.adk.events import Event  # noqa: E402
from google.adk.runners import InMemoryRunner  # noqa: E402
from google.genai import types  # noqa: E402

ASK = "adk_request_input"  # a workflow waits for a person


def typed(text):
    part = types.Part(text=text)
    return types.Content(role="user", parts=[part])


def reply(call, text):
    answer = types.FunctionResponse(
        id=call.id, name=call.name, response={"result": text}
    )
    part = types.Part(function_response=answer)
    return types.Content(role="user", parts=[part])


async def person_says(service, chat, name, text):
    """Puts the words of a person into the same chat."""
    part = types.Part(text=text)
    words = types.Content(role="model", parts=[part])
    chat = await service.get_session(
        app_name="staydesk", user_id="guest", session_id=chat.id
    )
    await service.append_event(
        chat, Event(author=name, content=words)
    )


async def talk(agent, lines, show=lambda who, text: None):
    """Plays the guest's lines; returns everything that happened.

    The entries of the log are pairs: who, and what. A special
    one is ("tokens", number), one for each call of the model.
    """
    runner = InMemoryRunner(agent=agent, app_name="staydesk")
    chat = await runner.session_service.create_session(
        app_name="staydesk", user_id="guest"
    )
    log, waiting = [], None

    def note(who, text):
        log.append((who, text))
        show(who, text)

    for line in lines:
        if callable(line):  # something happens at the hotel
            await line(runner.session_service, chat, note)
            continue
        note("guest", line)
        message = reply(waiting, line) if waiting else typed(line)
        waiting = None
        async for event in runner.run_async(
            user_id="guest",
            session_id=chat.id,
            new_message=message,
        ):
            if event.usage_metadata and not event.partial:
                used = event.usage_metadata.total_token_count
                log.append(("tokens", used or 0))
            for part in (
                event.content and event.content.parts
            ) or []:
                spoken = event.author == agent.name
                if spoken and part.text and not part.thought:
                    note("model", part.text.strip())
                call = part.function_call
                if call and call.name == ASK:
                    waiting = call
                    note("workflow", call.args["message"])
                elif call:
                    note("calls", call.name)
    return log
