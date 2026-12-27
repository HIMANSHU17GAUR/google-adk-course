"""Everything is broken. At least the customer gets a kind sentence."""

import asyncio

from google.adk.models import Gemini, LlmResponse
from google.genai import types

from agents.help_desk.agent import root_agent
from scripts.fallback import BROKEN, no_retry
from scripts.helper import ask

SORRY = (
    '{"next_step": "technician", "text": "Our assistant has a short break. '
    'A colleague will call you back today."}'
)


def on_error(callback_context, llm_request, error) -> LlmResponse:
    print("for our log:", type(error).__name__, getattr(error, "code", ""))
    return LlmResponse(content=types.ModelContent(SORRY))


broken = Gemini(model="gemini-3.8-flash", base_url=BROKEN, retry_options=no_retry)
agent = root_agent.clone(update={"model": broken, "on_model_error_callback": on_error})

if __name__ == "__main__":
    print("for the customer:", asyncio.run(ask(agent, "K-104 shows E07.")).text)
