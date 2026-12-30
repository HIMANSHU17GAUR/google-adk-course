"""Somebody talks to the front desk: python -m scripts.ask "When is my appointment?" """

import asyncio
import sys
import warnings

from google.adk.apps import App
from google.adk.runners import InMemoryRunner
from google.genai import types

from agents.front_desk.agent import root_agent

warnings.filterwarnings("ignore")


async def talk(
    agent, *questions: str, patient="Paul Berger", plugins=(), quiet=False
) -> list:
    runner = InMemoryRunner(
        app=App(name="green_door", root_agent=agent, plugins=list(plugins))
    )
    await runner.session_service.create_session(
        app_name="green_door",
        user_id="guest",
        session_id="chat",
        state={"patient": patient},
    )
    events = []
    for question in questions:
        quiet or print(f"\n{'they say':<11} {question}")
        async for event in runner.run_async(
            user_id="guest", session_id="chat", new_message=types.UserContent(question)
        ):
            events.append(event)
            for part in event.content.parts if event.content and not quiet else []:
                if part.function_call:
                    call = part.function_call
                    values = ", ".join(f"{k}={v!r}" for k, v in call.args.items())
                    print(f"{event.author:<11} -> {call.name}({values})")
                elif part.text and not event.partial and not part.thought:
                    print(f"{event.author:<11} {part.text.strip()}")
    return events


def results(events: list, tool: str) -> str:
    """Everything that a tool has really given back."""
    return " ".join(
        str(answer.response)
        for event in events
        for answer in event.get_function_responses()
        if answer.name == tool
    )


def mails(events: list) -> str:
    """Everything that the agent has written into a mail."""
    return " ".join(
        str(call.args)
        for event in events
        for call in event.get_function_calls()
        if call.name == "send_mail"
    )


if __name__ == "__main__":
    asyncio.run(talk(root_agent, *(sys.argv[1:] or ["Hello! When is my appointment?"])))
