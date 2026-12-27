"""Reads an instruction for an agent, and finds the holes in it."""

from typing import Literal

from google.adk.agents import Agent
from pydantic import BaseModel, Field

PARTS = Literal["role", "task", "context", "format", "rules", "example", "not_knowing"]


class Hole(BaseModel):
    part: PARTS
    problem: str = Field(description="What is missing, or what is not clear. Max 15 words")
    question: str = Field(description="One question to the author that closes the hole")


class Report(BaseModel):
    good: list[str] = Field(description="At most two things that are already good")
    fights: list[str] = Field(description="Rules that do not fit together. Often empty")
    holes: list[Hole] = Field(description="At most four, the most dangerous one first")


root_agent = Agent(
    name="hole_checker",
    model="gemini-3.8-flash",
    description="Finds holes in the instruction of an agent.",
    instruction="""You read the instruction of an AI agent, before it goes to real users.
Imagine a new colleague who gets only this text, and must do the job tomorrow.
Where would this colleague have to guess? These places are the holes.
Do not write a better text. Only find the holes, and ask.""",
    output_schema=Report,
)
