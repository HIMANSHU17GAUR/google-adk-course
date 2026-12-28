"""Read one page. ADK loads it in our program, or the model loads it at Google."""

import asyncio

from google.adk.agents import Agent
from google.adk.tools import url_context
from google.adk.tools.load_web_page import load_web_page

from scripts.helper import ask

QUESTION = ("Read https://adk.dev/integrations/google-maps/ and tell me in one sentence: "
            "what must my app show, when it uses answers from Google Maps?")


async def main():
    for name, tool in (("load_web_page", load_web_page), ("url_context", url_context)):
        agent = Agent(name="reader", model="gemini-3.8-flash", tools=[tool], instruction="Max 40 words.")
        result = await ask(agent, QUESTION)
        print(f"{name}: calls {[call for call, _ in result.calls]}, {result.tokens_in} tokens in, "
              f"{result.seconds:.1f} s\n   {result.text.strip()}\n")
    print("our own network?", load_web_page("http://localhost:8000/admin"))
    print("a file?         ", load_web_page("file:///etc/passwd"))


asyncio.run(main())
