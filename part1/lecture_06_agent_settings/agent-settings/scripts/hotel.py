"""From three stories to an agent: drafts for the mails of a small hotel."""

import asyncio
import textwrap

from google.adk.agents import Agent
from pydantic import BaseModel, Field

from scripts.helper import MODEL, ask


class Draft(BaseModel):
    for_person: bool = Field(description="True if a person must look at it first")
    text: str = Field(description="The draft for the guest")


agent = Agent(
    name="hotel_mail",
    model=MODEL,
    instruction="""You answer mails of guests, for the front desk of a small hotel.
Write a draft. Tom reads it, and he sends it.
Most guests read it on the phone, on their way to us.
At most 80 words. Begin with the name of the guest.
Language: the language of the guest. Japanese or Chinese: answer in English.

Use only these facts:
- The door closes at 11 pm. Later guests need a door code.
- A dog costs 15 euros a night. Dogs may not go into the breakfast room.
- Cancelling on the same day costs the first night.

Rules:
- Never write a door code. Say: you will get the code from my colleague.
- Arrival after midnight: for_person = true, Tom must stay awake.
- Illness, accident or death: one kind sentence, nothing about money,
  for_person = true.
- Not in the facts: say that a colleague will write today, for_person = true.""",
    output_schema=Draft,
)
MAILS = [
    "Hi, we arrive at 1 am, with our dog. What's the code for the door? Emma",
    "Hola, tengo que cancelar mi habitación de hoy. Mi madre está en el hospital. Luis",
    "朝食は何時からですか。よろしくお願いします。 Yuki",
]


async def main():
    answers = await asyncio.gather(*[ask(agent, mail) for mail in MAILS])
    for mail, (answer, _) in zip(MAILS, answers):
        draft = Draft.model_validate_json(answer)
        print(f"MAIL    {mail}\nPERSON  {draft.for_person}")
        for line in filter(None, draft.text.splitlines()):
            print(textwrap.indent(textwrap.fill(line, 90), "        "))
        print()


asyncio.run(main())
