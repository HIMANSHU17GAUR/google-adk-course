"""Answers from the hotel documents, always with the source."""

from typing import Literal

from google.adk import Agent, Workflow
from google.adk.models import Gemini
from google.adk.tools import ToolContext
from pydantic import BaseModel, Field

from .in_time import InTime
from .library import find


class Question(BaseModel):
    """A question about one hotel, not about free rooms."""

    hotel: Literal["seaview", "garden"]
    question: str = Field(description="in the words of the guest")


class Answer(BaseModel):
    found: bool = Field(
        description="is the answer in the sections?"
    )
    answer: str = Field(description="one or two short sentences")
    source: str = Field(
        description="the key of the section you used"
    )


def look_up(node_input: Question, ctx: ToolContext):
    """Step 1: the three best sections."""
    pieces = find(node_input.question, node_input.hotel)
    ctx.state["keys"] = list(pieces)
    text = "\n\n".join(
        f"[{key}]\n{body}" for key, body in pieces.items()
    )
    ask = f"Question: {node_input.question}"
    return f"{ask}\n\nSections:\n\n{text}"


reader = Agent(
    name="reader",
    model=InTime(inner=Gemini(model="gemini-3.5-flash")),
    instruction="""\
Answer the question only with the sections below.
If the answer is not there, set found to false. Never use your own
knowledge about hotels.""",
    output_schema=Answer,
)


def check_source(node_input: dict, ctx: ToolContext):
    """Step 3: is the source a section that we really gave?"""
    if (
        node_input["found"]
        and node_input["source"] in ctx.state["keys"]
    ):
        return {
            "answer": node_input["answer"],
            "source": node_input["source"],
        }
    return {
        "answer": None,
        "say": "I cannot find this in our hotel "
        "information. Shall I ask the front desk for you?",
    }


answering = Workflow(
    name="answering",
    description="Answers questions about breakfast, parking, "
    "pets, times, rules and everything else in the hotel.",
    input_schema=Question,
    edges=[("START", look_up, reader, check_source)],
)
