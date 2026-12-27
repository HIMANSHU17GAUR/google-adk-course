"""HR: the same form for each CV, so people can be compared fairly."""

import asyncio
from pathlib import Path
from typing import Literal

from google.adk.agents import Agent
from pydantic import BaseModel, Field

from scripts.helper import MODEL, ask

Skill = Literal["yes", "no", "not mentioned"]


class CV(BaseModel):
    years_in_shops: float = Field(description="Years with customers in a shop")
    till: Skill = Field(description="Has worked at a till")
    leads_people: Skill = Field(description="Has led a team")
    second_language: Skill
    question: str = Field(description="One question for the interview, max 15 words")


agent = Agent(
    name="cv_reader",
    model=MODEL,
    instruction="""You prepare interviews for a job in our shop. Today is December 2026.
Fill in the form with facts from the CV. "no" only if the CV says no.
Never use age, family, photo, religion or origin, not even in the question.
You do not decide who gets the job.""",
    output_schema=CV,
)


async def main():
    for file in sorted(Path("data/cvs").glob("*.txt")):
        form = CV.model_validate_json((await ask(agent, file.read_text()))[0])
        print(f"{file.stem:8} years {form.years_in_shops:<4} till: {form.till}, leads: "
              f"{form.leads_people}, language: {form.second_language}\n   ? {form.question}")


asyncio.run(main())
