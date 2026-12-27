"""One small helper: ask an agent, and measure time, tokens and tool calls."""

import logging
import os
import time
import warnings
from dataclasses import dataclass, field

from dotenv import load_dotenv
from google.adk.agents.run_config import RunConfig
from google.adk.runners import InMemoryRunner
from google.genai import types

load_dotenv()
os.environ["LITELLM_LOG"] = "CRITICAL"
warnings.filterwarnings("ignore")
logging.disable(logging.CRITICAL)


@dataclass
class Result:
    text: str = ""
    seconds: float = 0
    tokens_in: int = 0
    tokens_out: int = 0
    tools: list = field(default_factory=list)
    model: str = ""


async def ask(agent, *questions: str, config: RunConfig | None = None, result=None) -> Result:
    """Asks one question after the other in one conversation."""
    runner = InMemoryRunner(agent=agent)
    session = await runner.session_service.create_session(
        app_name=runner.app_name, user_id="anna"
    )
    result, start = result or Result(), time.time()
    for question in questions:
        async for event in runner.run_async(
            user_id="anna",
            session_id=session.id,
            new_message=types.UserContent(question),
            run_config=config or RunConfig(max_llm_calls=20),
        ):
            result.tools += [call.name for call in event.get_function_calls()]
            result.model = event.model_version or result.model
            if usage := event.usage_metadata:
                result.tokens_in += usage.prompt_token_count or 0
                result.tokens_out += (usage.candidates_token_count or 0) + (
                    usage.thoughts_token_count or 0
                )
            if event.is_final_response() and event.content:
                parts = event.content.parts or []
                result.text = "".join(p.text or "" for p in parts if not p.thought)
            result.seconds = time.time() - start
    return result
