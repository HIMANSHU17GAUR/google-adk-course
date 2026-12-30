"""One question: python -m scripts.ask "Which roses do you have?" """

import asyncio
import sys

from google.adk.apps import App
from google.adk.runners import InMemoryRunner
from google.genai import types

from agents.flower_desk.agent import root_agent
from watch.meter import Meter


def runner(*plugins) -> InMemoryRunner:
    return InMemoryRunner(app=App(name="red_tulip", root_agent=root_agent, plugins=list(plugins)))


async def ask(question: str, user="guest", feature="?", run=None) -> str:
    run = run or runner(Meter())
    session = await run.session_service.create_session(
        app_name="red_tulip", user_id=user, state={"feature": feature}
    )
    text = ""
    async for event in run.run_async(
        user_id=user, session_id=session.id, new_message=types.UserContent(question)
    ):
        if event.is_final_response() and event.content:
            text += "".join(p.text or "" for p in event.content.parts or [] if not p.thought)
    return text.strip()


if __name__ == "__main__":
    print(asyncio.run(ask(sys.argv[1])))
