"""Run one message through the agent; return the answer, seconds and tokens."""
import time

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from staydesk import root_agent

sessions = InMemorySessionService()          # the laptop default: memory only
runner = Runner(agent=root_agent, app_name="staydesk",
                session_service=sessions)


async def ask(guest, text):
    if not await sessions.get_session(app_name="staydesk", user_id=guest, session_id="s1"):
        await sessions.create_session(app_name="staydesk", user_id=guest, session_id="s1")
    start, answer, tokens, first = time.perf_counter(), "", 0, None
    message = types.Content(role="user", parts=[types.Part(text=text)])
    async for event in runner.run_async(user_id=guest, session_id="s1", new_message=message):
        if event.usage_metadata:
            tokens += event.usage_metadata.total_token_count or 0
        for part in (event.content.parts if event.content else None) or []:
            if part.text and not part.thought:
                answer += part.text
    return answer.strip(), time.perf_counter() - start, tokens
