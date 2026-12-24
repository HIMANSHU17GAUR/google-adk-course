"""Sorts the reviews of our guests. Nobody waits for an answer."""

from google.adk.agents import LlmAgent
from google.adk.models import BaseLlm, LlmResponse
from google.adk.tools import ToolContext
from google.genai import types

notes = {}  # in real life: a table with a unique key


def save_note(kind: str, tool_context: ToolContext) -> dict:
    """Save one review as praise or as a complaint."""
    sent = tool_context.state["trigger_delivery"]
    key = f"{sent['subscription']}/{sent['id']}"
    new = key not in notes
    notes[key] = kind
    print(f"  save_note {kind}, message {sent['id']}, new: {new}")
    return {"saved": kind}


class Robot(BaseLlm):
    """Plays the model: finds the word 'cold'."""

    model: str = "robot"

    async def generate_content_async(self, request, stream=False):
        last = request.contents[-1].parts[-1]
        if last.function_response:
            part = types.Part(text="Saved.")
        else:
            cold = "cold" in last.text
            kind = "complaint" if cold else "praise"
            call = types.FunctionCall(
                name="save_note", args={"kind": kind}
            )
            part = types.Part(function_call=call)
        yield LlmResponse(
            content=types.Content(role="model", parts=[part])
        )


root_agent = LlmAgent(
    name="reviews", model=Robot(), tools=[save_note]
)
