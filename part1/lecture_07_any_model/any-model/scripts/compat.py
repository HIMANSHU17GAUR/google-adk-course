"""One language for many servers: the address changes, the rest stays the same."""

import asyncio

from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm

from scripts.helper import ask

model = LiteLlm(
    model="openai/gemma4:e2b-it-q4_K_M",  # openai/ means: a server that speaks this language
    api_base="http://localhost:11434/v1",  # our laptop. Or vLLM, or a server of your company
    api_key="not-needed",
)
agent = Agent(name="local", model=model, instruction="Answer in one short sentence.")

print(asyncio.run(ask(agent, "Why does a coffee machine need to be cleaned?")).text)
