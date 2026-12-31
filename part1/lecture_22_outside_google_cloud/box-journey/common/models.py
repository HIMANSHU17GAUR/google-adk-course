"""Which model answers? One setting decides, and the agent doesn't change.
MODEL=gemini-3.5-flash-lite   Google
MODEL=house                   a small open model on our own computer, with Ollama
MODEL=practice                no model at all, for tests"""

import os

os.environ.setdefault("LITELLM_LOCAL_MODEL_COST_MAP", "True")  # don't fetch a price list from the internet

from google.adk.models.lite_llm import LiteLlm  # noqa: E402

from common.practice import Practice  # noqa: E402

NAME = os.getenv("MODEL", "gemini-3.5-flash-lite")


def house():
    return LiteLlm(
        model="ollama_chat/" + os.getenv("HOUSE_MODEL", "gemma4:e2b"),
        api_base=os.getenv("HOUSE", "http://localhost:11434"),
        temperature=0,
    )


def pick(name: str = NAME):
    return {"practice": Practice, "house": house}.get(name, lambda: name)()
