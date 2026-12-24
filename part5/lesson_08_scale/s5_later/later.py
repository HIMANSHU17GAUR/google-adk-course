"""A long job in a chat: say yes now, bring the result later.

python later.py      A robot plays the model. No call leaves here.
"""

import asyncio
import logging

from google.adk.agents import LlmAgent
from google.adk.models import BaseLlm, LlmResponse
from google.adk.runners import InMemoryRunner
from google.adk.tools import LongRunningFunctionTool, ToolContext
from google.genai import types

# The robot counts no tokens. ADK would write a note each time.
logging.getLogger("google_adk").setLevel(logging.ERROR)
NAMES = {"user_id": "asha", "session_id": "chat-1"}
jobs = {}  # in real life: a table


def order_offer(guests: int, tool_context: ToolContext) -> dict:
    """Order an offer for a group. A worker writes it later."""
    key = f"{tool_context.session.id}-offer-{guests}"
    if key not in jobs:  # one wish, one job
        jobs[key] = {
            "number": len(jobs) + 1,
            "call": tool_context.function_call_id,
        }
    return {
        "status": "working",
        "number": jobs[key]["number"],
        "ready": "by 18:00, also by e-mail",
    }


def result_of(job, offer):
    """The late answer to the old call. The id joins the two."""
    late = types.FunctionResponse(
        id=job["call"], name="order_offer", response=offer
    )
    part = types.Part(function_response=late)
    return types.Content(role="user", parts=[part])


class Robot(BaseLlm):
    """Plays the model with fixed rules."""

    model: str = "robot"

    async def generate_content_async(self, request, stream=False):
        print(f"  (pieces for the model: {len(request.contents)})")
        last = request.contents[-1].parts[-1]
        part = types.Part(text="You are welcome.")
        if last.function_response:
            found = last.function_response.response
            if found["status"] == "working":
                text = f"Offer {found['number']}: {found['ready']}."
            else:
                text = f"Your offer is ready: {found['file']}"
            part = types.Part(text=text)
        elif "offer" in last.text:
            call = types.FunctionCall(
                name="order_offer", args={"guests": 40}
            )
            part = types.Part(function_call=call)
        elif "breakfast" in last.text:
            part = types.Part(text="From 7:00 to 10:30.")
        yield LlmResponse(
            content=types.Content(role="model", parts=[part])
        )


agent = LlmAgent(
    name="staydesk",
    model=Robot(),
    tools=[LongRunningFunctionTool(order_offer)],
)


async def turn(runner, message):
    async for event in runner.run_async(
        new_message=message, **NAMES
    ):
        for part in event.content.parts:
            if part.function_call:
                print("  calls the tool", part.function_call.name)
            elif part.text:
                print("  StayDesk:", part.text)


def words(text):
    print("Asha:", text)
    part = types.Part(text=text)
    return types.Content(role="user", parts=[part])


async def main():
    runner = InMemoryRunner(agent=agent, app_name="staydesk")
    await runner.session_service.create_session(
        app_name="staydesk", **NAMES
    )
    await turn(runner, words("An offer for 40 guests, please."))
    await turn(runner, words("When is breakfast?"))
    await turn(runner, words("Did you start my offer?"))
    print("The worker is finished.")
    job = next(iter(jobs.values()))
    offer = {"status": "done", "file": "offer-1.pdf"}
    await turn(runner, result_of(job, offer))
    await turn(runner, words("Thank you!"))
    print("jobs:", len(jobs))


asyncio.run(main())
