"""One agent talks, and another one fills in the form."""

import asyncio

from google.adk.agents import Agent
from pydantic import BaseModel, Field

from scripts.helper import MODEL, ask


class Complaint(BaseModel):
    supplier: str | None
    invoice: str | None
    problem: str = Field(description="One short sentence, in English")


talker = Agent(
    name="talker",
    model=MODEL,
    instruction="""You talk to a supplier who has a problem. Find out the name of the
company, the invoice number and the problem. Ask one question at a time.""",
)
filler = Agent(
    name="filler",
    model=MODEL,
    instruction="Fill in the form from the conversation. If something is missing: null.",
    output_schema=Complaint,
)
MESSAGES = ["Hola, no hemos recibido el dinero.", "Somos Papel Azul.", "La factura BP-3102."]


async def main():
    _, session = await ask(talker, *MESSAGES)
    lines = [f"{e.author}: {e.content.parts[-1].text.strip()}" for e in session.events]
    print("\n".join(line[:110] for line in lines))
    answer, _ = await ask(filler, "\n".join(lines))
    print("---\n" + repr(Complaint.model_validate_json(answer)))


asyncio.run(main())
