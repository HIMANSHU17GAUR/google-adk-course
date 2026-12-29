"""A very thick folder: 5,000 pages. How long does it take to open it? This needs no model."""

import asyncio
import time
from pathlib import Path

from google.adk.events import Event
from google.adk.sessions.base_session_service import GetSessionConfig
from google.genai import types

from scripts.helper import APP
from scripts.storage import storage

PAGES = 5000


async def main():
    Path("thick.db").unlink(missing_ok=True)
    sessions = storage("file", "thick.db")
    session = await sessions.create_session(app_name=APP, user_id="ana", session_id="thick")
    start = time.perf_counter()
    for number in range(PAGES):
        await sessions.append_event(session, Event(author="user", content=types.UserContent(f"Sentence {number}. " * 20)))
    print(f"write {PAGES:,} pages:       {(time.perf_counter() - start) * 1000 / PAGES:>6.1f} ms for each page")

    for title, config in (("open the whole folder", None), ("only the last 20 pages", GetSessionConfig(num_recent_events=20))):
        start = time.perf_counter()
        found = await sessions.get_session(app_name=APP, user_id="ana", session_id="thick", config=config)
        print(f"{title:<23} {(time.perf_counter() - start) * 1000:>6.1f} ms, {len(found.events):,} pages")
    print(f"the file: {Path('thick.db').stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    asyncio.run(main())
