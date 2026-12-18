"""An AI judge in the loop (rules code cannot check)."""
from typing import Literal

from google.adk import Agent, Event, Workflow
from pydantic import BaseModel


class Verdict(BaseModel):
    grade: Literal["pass", "revise"]
    feedback: str


def setup(node_input: str):
    return Event(output=node_input,
                 state={"topic": node_input, "attempt": 0})


writer = Agent(
    name="writer",
    model="gemini-3.1-flash-lite",
    instruction="Explain {topic} to a 10-year-old in two "
                "sentences. Feedback to fix: {verdict?}",
)

judge = Agent(
    name="judge",
    model="gemini-3.5-flash",     # a stronger judge
    instruction="Would a 10-year-old understand this? "
                "Fail any jargon.",
    output_schema=Verdict,
    output_key="verdict",         # also saved to state
)


def route(node_input: Verdict, attempt: int):
    if node_input.grade == "pass" or attempt >= 2:
        return Event(route="done")
    return Event(output=node_input.feedback, route="again",
                 state={"attempt": attempt + 1})


def show(verdict: dict):
    return Event(message=f"Final verdict: {verdict['grade']}")


root_agent = Workflow(
    name="judge_loop",
    edges=[("START", setup, writer, judge, route),
           (route, {"again": writer, "done": show})],
)
