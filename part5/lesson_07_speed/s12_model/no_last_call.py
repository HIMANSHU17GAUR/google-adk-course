"""Does StayDesk need the last call of the model?

python no_last_call.py
"""

import asyncio

from desk import ASKED, app, front_desk
from google.adk.agents.run_config import RunConfig, StreamingMode
from google.adk.runners import InMemoryRunner
from google.genai import types
from timing import Timing


def stop_here(tool, args, tool_context, tool_response):
    """The words of the hotel documents are the answer."""
    if tool.name == "answering":
        tool_context.actions.skip_summarization = True


VERSIONS = {
    "as it is": None,
    "without last call": stop_here,
}


async def ask(desk):
    timing = Timing()
    runner = InMemoryRunner(app=desk(timing))
    chat = await runner.session_service.create_session(
        app_name="staydesk", user_id="guest"
    )
    async for event in runner.run_async(
        user_id="guest",
        session_id=chat.id,
        new_message=types.UserContent(ASKED),
        run_config=RunConfig(streaming_mode=StreamingMode.SSE),
    ):
        last = event
    calls = sum(n.startswith("model") for n, *_ in timing.steps)
    return calls, timing.total, last.content.parts[0]


async def main():
    await ask(app)  # warm up, not counted
    print("stand-in model")
    print("version             model calls   full answer")
    for name, callback in VERSIONS.items():
        front_desk.after_tool_callback = callback
        calls, seconds, last = await ask(app)
        print(f"{name:<20}{calls:^11}{seconds:>14.2f}")
        said = last.text or last.function_response.response
        print("  the page gets:", said)


if __name__ == "__main__":
    asyncio.run(main())
