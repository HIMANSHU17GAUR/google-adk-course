"""Runs one guest conversation and notes who does what."""

import logging
import os

os.environ["STAYDESK_DB"] = "try.db"
logging.getLogger("google_adk").setLevel(logging.ERROR)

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


async def talk(agent, lines, show=lambda who, text: None):
    """Plays the guest's lines; returns everything that happened."""
    runner = InMemoryRunner(agent=agent, app_name="staydesk")
    chat = await runner.session_service.create_session(
        app_name="staydesk", user_id="guest"
    )
    log, waiting = [], None

    def note(who, text):
        log.append((who, text))
        show(who, text)

    for line in lines:
        note("guest", line)
        message = reply(waiting, line) if waiting else typed(line)
        waiting = None
        async for event in runner.run_async(
            user_id="guest", session_id=chat.id, new_message=message
        ):
            for part in (
                event.content and event.content.parts
            ) or []:
                if part.text and not part.thought:
                    note("model", part.text.strip())
                call = part.function_call
                if call and call.name == ASK:
                    waiting = call
                    note("workflow", call.args["message"])
                elif call:
                    note("calls", call.name)
    return log
