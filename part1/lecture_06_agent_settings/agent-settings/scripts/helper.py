"""One small helper for all examples: ask an agent, and get the answer."""

import logging

from dotenv import load_dotenv
from google.adk.agents.run_config import RunConfig
from google.adk.runners import InMemoryRunner
from google.genai import types

load_dotenv()
logging.disable(logging.CRITICAL)
MODEL = "gemini-3.8-flash"


async def ask(target, *questions: str, state=None, user="anna", limit=20):
    """Asks one question after the other. Returns the last answer and the session."""
    is_app = hasattr(target, "root_agent") and hasattr(target, "plugins")
    runner = InMemoryRunner(app=target) if is_app else InMemoryRunner(agent=target)
    service = runner.session_service
    session = await service.create_session(
        app_name=runner.app_name, user_id=user, state=state
    )
    answer = ""
    for question in questions:
        message = types.Content(role="user", parts=[types.Part(text=question)])
        async for event in runner.run_async(
            user_id=user,
            session_id=session.id,
            new_message=message,
            run_config=RunConfig(max_llm_calls=limit),
        ):
            if event.is_final_response() and event.content:
                parts = event.content.parts or []
                answer = "".join(p.text or "" for p in parts if not p.thought)
    session = await service.get_session(
        app_name=runner.app_name, user_id=user, session_id=session.id
    )
    return answer, session
