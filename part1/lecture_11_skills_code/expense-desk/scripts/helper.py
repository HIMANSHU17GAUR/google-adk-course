"""A conversation with an agent. It counts the tokens, and it notes every call and every piece of code."""

import logging
import warnings
from dataclasses import dataclass, field

from google.adk.agents import RunConfig
from google.adk.artifacts import InMemoryArtifactService
from google.adk.memory import InMemoryMemoryService
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

warnings.filterwarnings("ignore")
logging.disable(logging.CRITICAL)      # only for a clean picture in this lesson


@dataclass
class Result:
    text: str = ""
    calls: list = field(default_factory=list)      # what the model wants
    answers: list = field(default_factory=list)    # what the tools give back
    waiting: list = field(default_factory=list)    # calls that wait for a person
    code: list = field(default_factory=list)       # code that the model has written
    output: list = field(default_factory=list)     # what this code has printed
    files: list = field(default_factory=list)      # pictures and other files
    tokens: list = field(default_factory=list)     # tokens of each request to the model


class Chat:
    def __init__(self, agent, user="sam", state=None):
        self.runner = Runner(agent=agent, app_name="paper_boat", session_service=InMemorySessionService(),
                             artifact_service=InMemoryArtifactService(), memory_service=InMemoryMemoryService())
        self.user, self.state, self.session = user, state or {"name": "Sam"}, None

    async def say(self, text: str, *files) -> Result:
        """The person writes a sentence, and can add files."""
        return await self._run([*files, types.Part(text=text)])

    async def reply(self, call, response: dict) -> Result:
        """The person answers a call that is waiting."""
        return await self._run([types.Part(function_response=types.FunctionResponse(
            id=call.id, name=call.name, response=response))])

    async def _run(self, parts) -> Result:
        self.session = self.session or await self.runner.session_service.create_session(
            app_name="paper_boat", user_id=self.user, state=self.state)
        result = Result()
        async for event in self.runner.run_async(
                user_id=self.user, session_id=self.session.id,
                new_message=types.UserContent(parts), run_config=RunConfig(max_llm_calls=20)):
            waiting = event.long_running_tool_ids or set()
            for call in event.get_function_calls():
                (result.waiting if call.id in waiting else result.calls).append(call)
            result.answers += [a.response for a in event.get_function_responses()]
            if event.usage_metadata and not event.partial:
                result.tokens.append(event.usage_metadata.prompt_token_count or 0)
            for part in (event.content.parts or []) if event.content else []:
                if part.executable_code:
                    result.code.append(part.executable_code.code)
                if part.code_execution_result:
                    result.output.append(part.code_execution_result.output or "")
                if part.inline_data and event.author != "user":
                    result.files.append(part.inline_data)
            if event.is_final_response() and event.content:
                result.text = "".join(p.text or "" for p in event.content.parts if not p.thought) or result.text
        return result


async def ask(agent, question: str, *files, **more) -> Result:
    return await Chat(agent, **more).say(question, *files)


def short(call) -> str:
    """load_skill(travel-policy) instead of a long line."""
    a = call.args or {}
    if "file_path" in a:
        return f"{call.name}({a.get('skill_name')}/{a['file_path']})"
    return f"{call.name}({' '.join(', '.join(str(v) for v in a.values()).split())})"
