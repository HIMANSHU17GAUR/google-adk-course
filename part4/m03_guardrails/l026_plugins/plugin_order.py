"""Plugin order matters. When several plugins implement the
same callback, ADK runs them in order and stops at the
first one that returns something. Two plugins that each
add a line to the reply show the effect.

    python plugin_order.py
"""
import asyncio

from google.adk import Agent
from google.adk.apps import App
from google.adk.plugins import BasePlugin
from google.genai import types

from ask import main as ask


class Stamp(BasePlugin):
    """Adds one line to every final reply."""

    def __init__(self, label):
        super().__init__(name=label)

    async def after_model_callback(self, *, callback_context,
                                   llm_response):
        c = llm_response.content
        if not c or any(p.function_call for p in c.parts):
            return None
        line = types.Part(text=f"\n[{self.name} was here]")
        new = types.Content(role=c.role,
                            parts=list(c.parts) + [line])
        return llm_response.model_copy(
            update={"content": new})


def app(plugins):
    agent = Agent(name="hello", model="gemini-3.5-flash",
                  instruction="Reply in one short sentence.")
    return App(name="hello", root_agent=agent,
               plugins=plugins)


async def main():
    for order in (["first", "second"], ["second", "first"]):
        print(f"\nplugins in this order: {order}")
        await ask(app([Stamp(n) for n in order]), "Hello!")


if __name__ == "__main__":
    asyncio.run(main())
