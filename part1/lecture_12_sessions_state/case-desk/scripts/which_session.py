"""Ana writes again. Go on with the old conversation, or start a new one? And a broom for very old ones."""

import asyncio
import time

from google.adk.sessions import InMemorySessionService

from scripts.helper import APP

HOUR = 3600


async def conversation_for(sessions, user: str, now: float):
    """The last conversation, if it is not older than 12 hours. If not, a new one."""
    old = (await sessions.list_sessions(app_name=APP, user_id=user)).sessions
    last = max(old, key=lambda session: session.last_update_time, default=None)
    if last and now - last.last_update_time < 12 * HOUR:
        return last, "go on"
    return await sessions.create_session(app_name=APP, user_id=user), "a new one"


async def sweep(sessions, days: int, now: float) -> int:
    """Deletes every conversation that nobody has touched for so many days. Runs each night."""
    old = [s for s in (await sessions.list_sessions(app_name=APP)).sessions
           if now - s.last_update_time > days * 24 * HOUR]
    for session in old:
        await sessions.delete_session(app_name=APP, user_id=session.user_id, session_id=session.id)
    return len(old)


async def main():
    sessions, start = InMemorySessionService(), time.time()
    for title, hours in (("Monday, 9 o'clock", 0), ("Monday, 11 o'clock", 2), ("Friday", 98)):
        session, answer = await conversation_for(sessions, "ana", start + hours * HOUR)
        print(f"{title:<20} {answer:<10} {session.id[:8]}")
    for days in (30, 91):
        gone = await sweep(sessions, 90, start + days * 24 * HOUR)
        left = len((await sessions.list_sessions(app_name=APP)).sessions)
        print(f"the broom after {days} days: {gone} deleted, {left} left")


if __name__ == "__main__":
    asyncio.run(main())
