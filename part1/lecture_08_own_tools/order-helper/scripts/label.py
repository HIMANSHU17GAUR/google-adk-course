"""The tool saves a file, and its text goes to the customer without another model call."""

import asyncio

from google.adk.agents import Agent, RunConfig
from google.adk.artifacts import InMemoryArtifactService
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.tools import ToolContext
from google.genai import types


async def make_label(order_id: str, tool_context: ToolContext) -> str:
    """Makes the return label for an order."""
    text = f"RETURN LABEL\nOrder {order_id}\nTo: Blue Tent, Hall 4, Porto"
    file = types.Part.from_bytes(data=text.encode(), mime_type="text/plain")
    version = await tool_context.save_artifact(f"label-{order_id}.txt", file)
    tool_context.actions.skip_summarization = True
    return f"Your label is ready: label-{order_id}.txt, version {version}"


async def main():
    agent = Agent(name="shop", model="gemini-3.5-flash-lite", tools=[make_label],
                  instruction="You help customers to send things back.")
    files, sessions = InMemoryArtifactService(), InMemorySessionService()
    runner = Runner(agent=agent, app_name="shop", session_service=sessions, artifact_service=files)
    await sessions.create_session(app_name="shop", user_id="ana", session_id="s1")
    model_calls = 0
    async for event in runner.run_async(user_id="ana", session_id="s1",
                                        new_message=types.UserContent("A label for A-1042, please."),
                                        run_config=RunConfig(max_llm_calls=5)):
        model_calls += bool(event.usage_metadata)
        for answer in event.get_function_responses():
            print("the customer sees:", answer.response["result"])
    print("model calls:", model_calls)
    saved = await files.load_artifact(app_name="shop", user_id="ana", session_id="s1",
                                      filename="label-A-1042.txt")
    print(saved.inline_data.data.decode())


asyncio.run(main())
