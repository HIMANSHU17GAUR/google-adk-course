"""Model governance at run time with module 13's agent: an
approved model answers and its version is recorded; a clone
set to an unapproved model is refused before any call.
Real model for the first request only.

    python -m governance.model_demo
"""
import asyncio
import json
import logging
import warnings

from google.adk.runners import InMemoryRunner
from google.genai import types

from backoffice import agent_m13
from backoffice.model_policy import LOG


async def ask(app, text):
    runner = InMemoryRunner(app=app)
    session = await runner.session_service.create_session(
        app_name=app.name, user_id="priya")
    reply = ""
    async for event in runner.run_async(
            user_id="priya", session_id=session.id,
            new_message=types.Content(
                role="user", parts=[types.Part(text=text)])):
        if event.content and event.is_final_response():
            reply = "".join(p.text or "" for p in
                            event.content.parts)
    await runner.close()
    return reply


def main():
    logging.getLogger("google_adk").setLevel(logging.CRITICAL)
    warnings.filterwarnings("ignore")
    LOG.unlink(missing_ok=True)
    app = agent_m13.app
    print("1. approved model")
    print("  ", asyncio.run(ask(app, "Where is A-1001?")))
    rogue = app.model_copy(update={
        "root_agent": app.root_agent.clone(
            update={"model": "gemini-experimental-x"})})
    print("2. the same agent, set to an unapproved model")
    print("  ", asyncio.run(ask(rogue, "Where is A-1001?")))
    print("3. the model log")
    for line in LOG.read_text().splitlines():
        row = json.loads(line)
        print("  ", {k: v for k, v in row.items()
                     if k != "time"})


if __name__ == "__main__":
    main()
