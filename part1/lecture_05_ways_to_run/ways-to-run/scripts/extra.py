"""More settings for one single run."""

import asyncio
from datetime import date

from dotenv import load_dotenv
from google.adk.agents.run_config import RunConfig
from google.adk.runners import InMemoryRunner
from google.adk.sessions.base_session_service import GetSessionConfig
from google.genai import types

from agents.parcel_agent.agent import root_agent

load_dotenv()
TODAY = f"Today is {date.today():%A, %d %B %Y}. The customer is Anna, a gold customer."

config = RunConfig(
    max_llm_calls=10,
    labels={"team": "service", "channel": "web"},
    custom_metadata={"ticket": "T-77"},
    get_session_config=GetSessionConfig(num_recent_events=50),
    model_input_context=[types.Content(role="user", parts=[types.Part(text=TODAY)])],
)


async def main():
    runner = InMemoryRunner(agent=root_agent)
    events = await runner.run_debug(
        "How many days do I have to wait for parcel A100?", run_config=config
    )
    print("My own note in the event:", events[-1].custom_metadata)
    session = await runner.session_service.get_session(
        app_name=runner.app_name, user_id="debug_user_id", session_id="debug_session_id"
    )
    print("Is the date saved in the session?", "Today is" in session.model_dump_json())


asyncio.run(main())
