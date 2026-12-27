"""Two rules that fight each other."""

import asyncio

from google.adk.agents import Agent

from scripts.helper import MODEL, ask

START = "You explain invoices to our shop managers. "
FIGHT = START + "Always be brief. Explain every detail, so nothing is unclear."
CLEAR = START + "Answer in at most 40 words. If there is more to say, offer it."
QUESTION = "Why does an invoice have a net amount and a total?"


async def main():
    for name, text in {"rules that fight": FIGHT, "one clear rule": CLEAR}.items():
        agent = Agent(name="explainer", model=MODEL, instruction=text)
        answers = await asyncio.gather(*[ask(agent, QUESTION) for _ in range(6)])
        print(f"{name:17} words:", [len(answer.split()) for answer, _ in answers])


asyncio.run(main())
