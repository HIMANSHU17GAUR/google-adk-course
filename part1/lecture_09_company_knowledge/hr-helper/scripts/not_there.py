"""Five questions with an answer in the handbook, and five without. Can the score tell us?"""

import asyncio

from google.adk.agents import Agent

from library.search import search
from scripts.ask_handbook import agent as strict
from scripts.ask_handbook import search_handbook
from scripts.helper import ask

IN = ["My grandma died. Do I get time off?", "Can I keep my wedding ring on?", "My work boots are broken.",
      "I want to see the world for two months.", "It smells strange next to the oven."]
OUT = ["Can I bring my dog to work?", "Do you pay for my glasses?", "Can I work from home?",
       "Do I get a free parking place?", "Do you pay for my bus ticket to work?"]

weak = Agent(name="hr", model="gemini-3.5-flash-lite", tools=[search_handbook],
             instruction="You are the friendly HR helper of a bakery. Max 25 words.")


async def main():
    for name, questions in (("the answer IS in the handbook", IN), ("the answer is NOT there", OUT)):
        print(name)
        for question in questions:
            print(f"  {search(question, 1)[0]['score']:.3f}  {question}")
    for name, agent in (("friendly", weak), ("strict", strict)):
        print(f"{name}:")
        for question in (OUT[1], OUT[3]):
            print("  ", question, "->", (await ask(agent, question)).text.strip()[:110].replace("\n", " "))


asyncio.run(main())
