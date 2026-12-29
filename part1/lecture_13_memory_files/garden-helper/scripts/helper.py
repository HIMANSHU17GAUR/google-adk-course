"""A garden helper that can talk. Sessions, memory and files come from outside, so that we can change them."""

import logging
import warnings
from dataclasses import dataclass, field

from google.adk.agents import RunConfig
from google.adk.apps import App
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

warnings.filterwarnings("ignore")
logging.disable(logging.CRITICAL)      # only for a clean picture in this lesson

APP = "garden_helper"


@dataclass
class Result:
    text: str = ""
    tokens: list = field(default_factory=list)      # tokens of each request to the model
    tools: list = field(default_factory=list)       # which tools were used
    cached: int = 0
    events: list = field(default_factory=list)
    waiting: list = field(default_factory=list)     # tools that wait for a yes


class Shop:
    """The program around the agent, with its three cabinets: sessions, memory and files."""

    def __init__(self, agent, sessions=None, memory=None, files=None, plugins=(), **app):
        self.sessions = sessions or InMemorySessionService()
        self.memory, self.files = memory, files
        self.runner = Runner(app=App(name=APP, root_agent=agent, plugins=list(plugins), **app),
                             session_service=self.sessions, memory_service=memory, artifact_service=files,
                             auto_create_session=True)

    async def say(self, user: str, talk: str, text: str, *files: types.Part) -> Result:
        """One question of a user, in the conversation with this name."""
        return await self._run(user, talk, types.UserContent([*files, text]))

    async def press(self, user: str, talk: str, button, yes: bool) -> Result:
        """The customer presses yes or no, for a tool that waits."""
        answer = types.FunctionResponse(id=button.id, name=button.name, response={"confirmed": yes})
        return await self._run(user, talk, types.UserContent([types.Part(function_response=answer)]))

    async def _run(self, user: str, talk: str, message: types.Content) -> Result:
        result = Result()
        async for event in self.runner.run_async(user_id=user, session_id=talk, new_message=message,
                                                 run_config=RunConfig(max_llm_calls=12)):
            result.events.append(event)
            result.tools += [call.name for call in event.get_function_calls()]
            result.waiting += [call for call in event.get_function_calls() if call.name == "adk_request_confirmation"]
            if event.usage_metadata:
                result.tokens.append(event.usage_metadata.prompt_token_count or 0)
                result.cached += event.usage_metadata.cached_content_token_count or 0
            if event.is_final_response() and event.content:
                result.text = "".join(p.text or "" for p in event.content.parts if not p.thought).strip() or result.text
        return result

    async def session(self, user: str, talk: str):
        return await self.sessions.get_session(app_name=APP, user_id=user, session_id=talk)
