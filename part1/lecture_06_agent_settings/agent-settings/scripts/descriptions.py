"""The description of a field goes to the model."""

import asyncio
from pathlib import Path

from google.adk.agents import Agent
from pydantic import BaseModel, Field

from scripts.helper import MODEL, ask


class Vague(BaseModel):
    amount: float
    date: str
    what: str


class Clear(BaseModel):
    amount: float = Field(description="The total that we have to pay, with VAT")
    date: str = Field(description="Last day to pay, like 2026-12-31")
    what: str = Field(description="What we bought, in at most three words")


async def main():
    text = Path("data/invoices/08_two_rates.txt").read_text()
    for form in (Vague, Clear):
        agent = Agent(name="reader", model=MODEL, output_schema=form,
                      instruction="Read the invoice.")
        answers = await asyncio.gather(*[ask(agent, text) for _ in range(3)])
        print("---", form.__name__)
        for answer, _ in answers:
            print(form.model_validate_json(answer))


asyncio.run(main())
