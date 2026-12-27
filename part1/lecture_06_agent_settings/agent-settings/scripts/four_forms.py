"""Four kinds of forms: a list, a decision, points, and labels."""

import asyncio
from typing import Literal

from google.adk.agents import Agent
from pydantic import BaseModel, Field

from scripts.helper import MODEL, ask


class Decision(BaseModel):
    answer: bool
    reason: str = Field(description="At most eight words")


class Points(BaseModel):
    points: int = Field(ge=1, le=5)  # Literal works only with texts
    reason: str = Field(description="At most eight words")


class Labels(BaseModel):
    team: Literal["finance", "warehouse", "it", "nobody"]
    language: str = Field(description="Two letters, like en")


MAIL = """Hallo, 4 der 10 Lampen sind kaputt angekommen. Können Sie die Rechnung
NL-9021 bitte korrigieren? Danke für die schnelle Hilfe letzte Woche!"""
TASKS = {
    "a list": (list[str], "Write all numbers and codes from the mail."),
    "a decision": (Decision, "Does somebody have to answer this mail today?"),
    "points": (Points, "How happy is the customer? 1 is very angry, 5 is very happy."),
    "labels": (Labels, "Which team has to work on this mail?"),
}


async def main():
    for name, (form, text) in TASKS.items():
        agent = Agent(name="reader", model=MODEL, instruction=text, output_schema=form)
        answer, _ = await ask(agent, MAIL)
        print(f"{name:10} -> {' '.join(answer.split())}")


asyncio.run(main())
