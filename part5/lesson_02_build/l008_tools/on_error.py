"""A plan for a broken tool. A stand-in model, no Gemini."""
import asyncio
import logging
import os
from pathlib import Path

from google.adk import Agent
from google.adk.runners import InMemoryRunner
from google.genai import types
from stand_in import StandIn
from tools import check_rooms

MODEL = "gemini-3.5-flash"
log = logging.getLogger("staydesk")


def tool_failed(tool, args, tool_context, error):
    log.error("%s failed: %r", tool.name, error)
    return {"error": "The booking system does not answer now. "
                     "Say it is not confirmed. Offer Meera."}


root_agent = Agent(
    name="front_desk",
    model=MODEL,
    tools=[check_rooms],
    on_tool_error_callback=tool_failed,
)


async def main():
    os.environ["STAYDESK_DB"] = "broken.db"
    Path("broken.db").write_text("This is not a database.\n" * 100)
    stay = {"room_type": "seaview-double",
            "arrive": "2027-01-08", "leave": "2027-01-10"}
    actor = StandIn(answers=[
        types.Part.from_function_call(name="check_rooms", args=stay),
        types.Part(text="Sorry, I cannot see the rooms now.")])
    runner = InMemoryRunner(app_name="on_error",
                            agent=root_agent.clone(update={"model": actor}))
    chat = await runner.session_service.create_session(
        app_name="on_error", user_id="guest")
    question = types.Content(role="user", parts=[
        types.Part(text="Is a double room free?")])
    async for event in runner.run_async(user_id="guest", session_id=chat.id,
                                        new_message=question):
        for part in event.content.parts:
            if part.function_response:
                print("the model reads:", part.function_response.response)
            if part.text:
                print("the guest reads:", part.text)


if __name__ == "__main__":
    logging.basicConfig(format="in our log:      %(message)s")
    logging.getLogger("google_adk").setLevel(logging.CRITICAL)
    asyncio.run(main())
