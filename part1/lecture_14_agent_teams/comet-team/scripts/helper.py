"""Talks to an agent or to a team, and writes down who did what."""

import logging
import textwrap
import warnings
from dataclasses import dataclass, field

from google.adk.agents import RunConfig
from google.adk.agents.invocation_context import LlmCallsLimitExceededError
from google.adk.apps import App
from google.adk.runners import InMemoryRunner
from google.genai import types

warnings.filterwarnings("ignore")
logging.disable(logging.CRITICAL)      # only for a clean picture in this lesson


def nice(text: str) -> str:
    """Long lines are hard to read. So this makes short ones."""
    return textwrap.fill(" ".join(text.split()), 108, subsequent_indent="      ")


@dataclass
class Result:
    text: str = ""
    who: str = ""                                   # the author of the last answer
    path: list = field(default_factory=list)        # who called which tool
    tokens: list = field(default_factory=list)      # tokens of each request to the model
    waiting: list = field(default_factory=list)     # tools that wait for a yes
    events: list = field(default_factory=list)


class Talk:
    """One conversation of one customer."""

    def __init__(self, agent, customer="C-1001", plugins=(), **app):
        self.runner = InMemoryRunner(app=App(name="comet", root_agent=agent, plugins=list(plugins), **app))
        self.customer, self.session = customer, None

    async def say(self, text: str) -> Result:
        return await self._run(types.UserContent(text))

    async def press(self, button, yes: bool) -> Result:
        answer = types.FunctionResponse(id=button.id, name=button.name, response={"confirmed": yes})
        return await self._run(types.UserContent([types.Part(function_response=answer)]))

    async def _run(self, message: types.Content) -> Result:
        if not self.session:
            self.session = (await self.runner.session_service.create_session(
                app_name="comet", user_id=self.customer, state={"customer": self.customer})).id
        result = Result()
        try:
            async for event in self.runner.run_async(user_id=self.customer, session_id=self.session, new_message=message,
                                                     run_config=RunConfig(max_llm_calls=20)):
                result.events.append(event)
                for call in event.get_function_calls():
                    if call.name == "adk_request_confirmation":
                        result.waiting.append(call)
                    elif call.name == "transfer_to_agent":
                        result.path.append(f"{event.author} -> {call.args.get('agent_name')}")
                    else:
                        result.path.append(f"{event.author}: {call.name}")
                if event.usage_metadata:
                    result.tokens.append(event.usage_metadata.prompt_token_count or 0)
                if event.is_final_response() and event.content and event.content.parts:
                    text = " ".join("".join(p.text or "" for p in event.content.parts if not p.thought).split())
                    result.text, result.who = text or result.text, event.author
        except LlmCallsLimitExceededError:
            result.text = "STOPPED after 20 requests"
        return result

    async def get(self):
        return await self.runner.session_service.get_session(app_name="comet", user_id=self.customer, session_id=self.session)
