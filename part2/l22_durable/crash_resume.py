"""start: run the job (it may crash). resume: finish it."""
import asyncio
import sys

from google.adk.runners import Runner
from google.adk.sessions import DatabaseSessionService
from google.genai import types

from nightly_report.agent import app

DB = "sqlite+aiosqlite:///jobs.db"     # survives restarts


async def main(mode):
    sessions = DatabaseSessionService(db_url=DB)
    runner = Runner(app=app, session_service=sessions)
    if mode == "start":
        await sessions.create_session(
            app_name=app.name, user_id="ops",
            session_id="night")
        msg = types.Content(role="user",
                            parts=[types.Part(text="run")])
        kwargs = {"new_message": msg}
    else:
        s = await sessions.get_session(
            app_name=app.name, user_id="ops",
            session_id="night")
        last = s.events[-1].invocation_id
        print("resuming invocation", last)
        kwargs = {"invocation_id": last}
    async for e in runner.run_async(
            user_id="ops", session_id="night", **kwargs):
        if e.content and e.content.parts:
            print(e.content.parts[0].text)


asyncio.run(main(sys.argv[1]))
