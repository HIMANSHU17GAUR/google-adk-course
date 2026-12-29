"""Runs a workflow, and shows each step."""

import logging
import textwrap
import warnings
from dataclasses import dataclass, field

from google.adk.apps import App
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

warnings.filterwarnings("ignore")
logging.disable(logging.CRITICAL)      # only for a clean picture in this lesson


def nice(text, name: str = "") -> str:
    """Long lines are hard to read. So this makes short ones."""
    space = 16 if name else 0
    return textwrap.fill(" ".join(str(text).split()), 108, initial_indent=f"{name:<{space}}", subsequent_indent=" " * space)


@dataclass
class Result:
    steps: list = field(default_factory=list)       # (name of the step, output, route)
    text: str = ""                                  # what the user sees
    question: object = None                         # somebody has to answer this
    tokens: int = 0
    requests: int = 0
    events: list = field(default_factory=list)

    @property
    def names(self) -> list[str]:
        return [name for name, _, _ in self.steps]

    @property
    def questions(self) -> list:
        return [call for event in self.events for call in event.get_function_calls() if call.name == "adk_request_input"]


class Desk:
    """One conversation with a workflow."""

    def __init__(self, root, sessions=None, session_id=None, show=False):
        self.runner = Runner(app=App(name="invoices", root_agent=root), session_service=sessions or InMemorySessionService())
        self.session_id, self.show, self.ready = session_id, show, False

    async def send(self, message) -> Result:
        return await self._run(message if isinstance(message, types.Content) else types.UserContent(message))

    async def reply(self, question, value) -> Result:
        answer = types.FunctionResponse(id=question.id, name=question.name, response=value if isinstance(value, dict) else {"result": value})
        return await self._run(types.UserContent([types.Part(function_response=answer)]))

    async def _run(self, message) -> Result:
        service = self.runner.session_service
        if not self.ready:
            found = self.session_id and await service.get_session(app_name="invoices", user_id="office", session_id=self.session_id)
            self.session_id = (found or await service.create_session(app_name="invoices", user_id="office", session_id=self.session_id)).id
            self.ready = True
        result = Result()
        async for event in self.runner.run_async(user_id="office", session_id=self.session_id, new_message=message):
            result.events.append(event)
            name = event.node_info.path.split("/")[-1].split("@")[0]
            if event.usage_metadata:
                result.tokens += event.usage_metadata.total_token_count or 0
                result.requests += 1
            if event.output is not None or event.actions.route is not None:
                result.steps.append((name, event.output, event.actions.route))
            for call in event.get_function_calls():
                if call.name == "adk_request_input":
                    result.question = call
                    result.steps.append((name, "a question for a person", None))
            if event.content and event.output is None and not event.get_function_calls():
                result.text = "".join(part.text or "" for part in event.content.parts) or result.text
                result.steps.append((name, result.text, None))
            if self.show:
                show(event, name)
        return result


def show(event, name: str) -> None:
    """One line for each thing that happens."""
    if event.actions.route is not None:
        print(nice(f"route: {event.actions.route}", name))
    if event.output is not None:
        print(nice(repr(event.output), name))
    for call in event.get_function_calls():
        if call.name == "adk_request_input":
            print(nice(f"QUESTION: {call.args['message']}", name))
    if event.content and event.output is None and not event.get_function_calls():
        print(nice("says: " + "".join(part.text or "" for part in event.content.parts), name))
