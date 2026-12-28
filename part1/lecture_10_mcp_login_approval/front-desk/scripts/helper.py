"""A conversation with an agent. New today: it can stop, wait for a person, and go on."""

import logging
import warnings
from dataclasses import dataclass, field

from google.adk.agents import RunConfig
from google.adk.runners import InMemoryRunner
from google.genai import types

warnings.filterwarnings("ignore")
logging.disable(logging.CRITICAL)      # only for a clean picture in this lesson


@dataclass
class Result:
    text: str = ""
    calls: list = field(default_factory=list)      # what the model wants
    answers: list = field(default_factory=list)    # what the tools give back
    waiting: list = field(default_factory=list)    # calls that wait for a person
    tokens_in: int = 0


class Chat:
    def __init__(self, agent, user="leo", state=None, plugins=None):
        self.runner = InMemoryRunner(agent=agent, app_name="hotel", plugins=plugins)
        self.user, self.state, self.session = user, state, None

    async def say(self, text: str) -> Result:
        """The person writes a sentence."""
        return await self._run(types.Part(text=text))

    async def reply(self, call, response: dict) -> Result:
        """The person answers a call that is waiting. The id shows which one."""
        return await self._run(types.Part(function_response=types.FunctionResponse(
            id=call.id, name=call.name, response=response)))

    async def _run(self, part) -> Result:
        service = self.runner.session_service
        self.session = self.session or await service.create_session(
            app_name="hotel", user_id=self.user, state=self.state)
        result = Result()
        async for event in self.runner.run_async(
                user_id=self.user, session_id=self.session.id,
                new_message=types.UserContent([part]), run_config=RunConfig(max_llm_calls=12)):
            waiting = event.long_running_tool_ids or set()
            for call in event.get_function_calls():
                (result.waiting if call.id in waiting else result.calls).append(call)
            result.answers += [a.response for a in event.get_function_responses()]
            if event.usage_metadata and not event.partial:
                result.tokens_in += event.usage_metadata.prompt_token_count or 0
            if event.is_final_response() and event.content:
                result.text = "".join(p.text or "" for p in event.content.parts if not p.thought)
        return result


async def ask(agent, question: str, **more) -> Result:
    return await Chat(agent, **more).say(question)


def names(calls) -> list[str]:
    return [call.name for call in calls]
