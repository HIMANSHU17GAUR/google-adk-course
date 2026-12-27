"""Our own model class: easy questions to a small model, difficult ones to a big one."""

import asyncio

from google.adk.models import BaseLlm, Gemini
from google.genai import types

from agents.help_desk.agent import root_agent
from scripts.helper import ask

DIFFICULT = ("again", "third time", "smoke", "burning", "lawyer", "cancel")


class Router(BaseLlm):
    model: str = "router"
    small: BaseLlm = Gemini(model="gemini-3.5-flash-lite")
    big: BaseLlm = Gemini(model="gemini-4-neon")

    def choose(self, request) -> BaseLlm:
        texts = [part.text or "" for content in request.contents
                 for part in content.parts or [] if content.role == "user"]
        words = " ".join(texts).lower()
        return self.big if any(word in words for word in DIFFICULT) else self.small

    async def generate_content_async(self, llm_request, stream=False):
        chosen = self.choose(llm_request)
        print("   ->", chosen.model)
        llm_request.model = chosen.model
        async for response in chosen.generate_content_async(llm_request, stream):
            yield response


async def main():
    agent = root_agent.clone(update={"model": Router()})
    for ticket in ("K-104 shows E07. What can I do?",
                   "K-104 says E07 again, for the third time today."):
        print(ticket)
        print("  ", (await ask(agent, ticket)).text[:150])


if __name__ == "__main__":
    asyncio.run(main())
