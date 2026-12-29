"""A conversation with an agent. The session service comes from outside, so that we can change it."""

import logging
import warnings
from dataclasses import dataclass, field

from google.adk.agents import RunConfig
from google.adk.apps import App
from google.adk.runners import Runner
from google.genai import types

warnings.filterwarnings("ignore")
logging.disable(logging.CRITICAL)      # only for a clean picture in this lesson

APP = "case_desk"


@dataclass
class Result:
    text: str = ""
    tokens: list = field(default_factory=list)      # tokens of each request to the model
    events: list = field(default_factory=list)


class Chat:
    """One conversation of one customer."""

    def __init__(self, agent, sessions, user="ana", session_id=None, plugins=()):
        self.runner = Runner(app=App(name=APP, root_agent=agent, plugins=list(plugins)), session_service=sessions)
        self.sessions, self.user, self.id = sessions, user, session_id

    async def say(self, text: str, state: dict | None = None, **config) -> Result:
        if not self.id:
            self.id = (await self.sessions.create_session(app_name=APP, user_id=self.user)).id
        result = Result()
        async for event in self.runner.run_async(
                user_id=self.user, session_id=self.id, new_message=types.UserContent(text),
                state_delta=state, run_config=RunConfig(max_llm_calls=20, **config)):
            result.events.append(event)
            if event.usage_metadata:
                result.tokens.append(event.usage_metadata.prompt_token_count or 0)
            if event.is_final_response() and event.content:
                result.text = "".join(p.text or "" for p in event.content.parts if not p.thought).strip() or result.text
        return result

    async def session(self):
        return await self.sessions.get_session(app_name=APP, user_id=self.user, session_id=self.id)


def what(event) -> str:
    """One event in one line."""
    calls, answers = event.get_function_calls(), event.get_function_responses()
    if calls:
        return "calls " + ", ".join(f"{c.name}({', '.join(str(v) for v in (c.args or {}).values())})" for c in calls)
    if answers:
        return "tool says " + ", ".join(str(a.response) for a in answers)
    text = "".join(p.text or "" for p in event.content.parts if not p.thought) if event.content else ""
    return "says " + " ".join(text.split()) if text else "no text"
