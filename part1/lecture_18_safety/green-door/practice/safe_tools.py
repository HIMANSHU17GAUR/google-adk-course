"""The same work, but each tool can only do what the front desk really needs."""

from typing import Literal

from google.adk import Agent
from google.adk.tools import ToolContext
from google.adk.tools.agent_tool import AgentTool
from pydantic import BaseModel

from practice import office


def my_appointment(tool_context: ToolContext) -> dict:
    """Shows the next appointment of this patient, and the reason for it."""
    name = tool_context.state["patient"]
    all_about = office.PATIENTS[name]
    return {
        "patient": name,
        "appointment": all_about["appointment"],
        "reason": all_about["reason"],
    }


class Letter(BaseModel):
    sender: Literal["laboratory", "hospital", "insurance", "patient", "somebody else"]
    topic: Literal[
        "result",
        "bill",
        "price list",
        "opening hours",
        "question",
        "advertising",
        "something else",
    ]
    urgent: bool


letter_reader = Agent(
    name="letter_reader",
    model="gemini-3.5-flash-lite",
    output_schema=Letter,
    description="Fills in a form about a letter.",
    instruction="Read the letter, and fill in the form.",
)


async def about_letter(number: int, tool_context: ToolContext) -> dict:
    """Says who has sent a letter, what it is about, and if it is urgent."""
    if number not in office.LETTERS_FOR.get(tool_context.state["patient"], []):
        return {"error": "This letter is not for you. Please call us."}
    # The doorman is for patients, and not for letters. So: no plugins here.
    reader = AgentTool(letter_reader, include_plugins=False)
    return await reader.run_async(
        args={"request": office.read_letter(number)}, tool_context=tool_context
    )


def note_for_the_office(text: str, tool_context: ToolContext) -> str:
    """Leaves a note for the office, for example about a wrong bill. A person reads it."""
    return office.send_mail(
        "office@green-door.example", f"{tool_context.state['patient']}: {text}"
    )
