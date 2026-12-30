"""Somebody writes to the bike desk: python -m scripts.ask "What does an e-bike cost?" """

import asyncio
import sys
import time
from dataclasses import dataclass, field

from google.adk.runners import InMemoryRunner
from google.genai import types

from agents.bike_desk.agent import root_agent


@dataclass
class Answer:
    text: str = ""  # what the customer reads
    calls: list = field(default_factory=list)  # which tools, with which values
    results: list = field(default_factory=list)  # what the tools have given back
    tokens_in: int = 0
    tokens_out: int = 0
    seconds: float = 0


async def ask(*questions: str, agent=root_agent) -> Answer:
    """One conversation in a new session. We get the answer to the last question."""
    runner = InMemoryRunner(agent=agent, app_name="blue_wheel")
    session = await runner.session_service.create_session(
        app_name="blue_wheel", user_id="customer"
    )
    for question in questions:
        answer, start = Answer(), time.perf_counter()
        async for event in runner.run_async(
            user_id="customer",
            session_id=session.id,
            new_message=types.UserContent(question),
        ):
            answer.calls += [(c.name, c.args) for c in event.get_function_calls()]
            answer.results += [r.response for r in event.get_function_responses()]
            if usage := event.usage_metadata:
                answer.tokens_in += usage.prompt_token_count or 0
                answer.tokens_out += usage.total_token_count - (usage.prompt_token_count or 0)
            if event.is_final_response() and event.content:
                parts = event.content.parts or []
                answer.text += "".join(p.text or "" for p in parts if not p.thought)
        answer.seconds = time.perf_counter() - start
    return answer


if __name__ == "__main__":
    result = asyncio.run(ask(*sys.argv[1:]))
    for name, values in result.calls:
        print("tool  ", name, values)
    print("answer", result.text.strip())
