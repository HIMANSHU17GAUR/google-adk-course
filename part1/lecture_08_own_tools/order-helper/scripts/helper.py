"""Runs an agent once and collects what we want to see."""

import logging
import time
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
    seconds: float = 0
    calls: list = field(default_factory=list)      # what the model wants
    answers: list = field(default_factory=list)    # what our function gives back
    tokens_in: int = 0
    tokens_out: int = 0
    model_calls: int = 0


async def ask(agent, *questions: str, state=None, config=None, plugins=None, show=False) -> Result:
    runner = InMemoryRunner(agent=agent, app_name="shop", plugins=plugins)
    session = await runner.session_service.create_session(
        app_name="shop", user_id="user", state=state)
    result, start = Result(), time.time()
    for question in questions:
        message = types.UserContent(question)
        async for event in runner.run_async(
                user_id="user", session_id=session.id, new_message=message,
                run_config=config or RunConfig(max_llm_calls=12)):
            for call in event.get_function_calls():
                result.calls.append((call.name, dict(call.args or {})))
                if show:
                    print("  model wants:", call.name, dict(call.args or {}))
            for answer in event.get_function_responses():
                result.answers.append(answer.response)
                if show:
                    print("  tool gives: ", answer.response)
            if event.usage_metadata and not event.partial:
                result.model_calls += 1
                result.tokens_in += event.usage_metadata.prompt_token_count or 0
                result.tokens_out += ((event.usage_metadata.candidates_token_count or 0)
                                      + (event.usage_metadata.thoughts_token_count or 0))
            if event.is_final_response() and event.content:
                result.text = "".join(p.text or "" for p in event.content.parts if not p.thought)
    result.seconds = time.time() - start
    return result
