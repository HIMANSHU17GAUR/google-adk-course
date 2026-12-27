"""Customer service: four rules, six customers. And then a fifth rule."""

import asyncio
import sys
from typing import Literal

from google.adk.agents import Agent
from pydantic import BaseModel, Field

from scripts.helper import MODEL, ask


class Reply(BaseModel):
    decision: Literal["accept", "refuse", "person"]
    text: str = Field(description="The answer for the customer, at most 25 words")


RULES = """You answer customers of Sample Shop who want to return something.
Our rules:
1. 30 days, counted from the day of the purchase.
2. Only with the receipt, or a photo of it.
3. No opened food.
4. Something broken is always accepted with a receipt, up to 2 years.
{fifth}
Use only these rules. If a rule does not fit, or if you are not sure, or if the
customer is very upset: decision = person. Never promise anything else."""
FIFTH = "5. A present without a receipt: a person looks for a solution."
agent = Agent(
    name="return_desk",
    model=MODEL,
    instruction=RULES.replace("{fifth}", FIFTH if "5" in sys.argv else ""),
    output_schema=Reply,
)
CUSTOMERS = {
    "accept": "I bought a lamp 12 days ago. I have the receipt, but I don't like the colour.",
    "refuse": "I bought this chair 45 days ago, here is the receipt. It's too big for my room.",
    "accept ": "My kettle stopped working after 7 months. I have a photo of the receipt.",
    "refuse ": "The cheese doesn't taste good. I've opened it yesterday, here is the receipt.",
    "person": "I got the lamp as a present, so I have no receipt. Can I swap it?",
    "person ": "Your heater burned my curtain! I want to talk to somebody NOW.",
}


async def main():
    answers = await asyncio.gather(*[ask(agent, text) for text in CUSTOMERS.values()])
    for right, text, (answer, _) in zip(CUSTOMERS, CUSTOMERS.values(), answers):
        reply = Reply.model_validate_json(answer)
        mark = "okay " if reply.decision == right.strip() else "CHECK"
        print(f"{mark} {reply.decision:7} <- {text[:62]}\n      {reply.text}")


asyncio.run(main())
