"""Four kinds of state. Who can see what? This needs no model."""

import asyncio

from google.adk.sessions import InMemorySessionService

from scripts.helper import APP


async def main():
    sessions = InMemorySessionService()
    monday = await sessions.create_session(app_name=APP, user_id="ana", state={
        "order": 1042, "user:name": "Ana", "app:notice": "closed on 6 January", "temp:draft": "Dear Ana"})
    friday = await sessions.create_session(app_name=APP, user_id="ana")
    ben = await sessions.create_session(app_name=APP, user_id="ben")
    keys = ("order", "user:name", "app:notice", "temp:draft")
    print(f"{'':<24}" + "".join(f"{key:<14}" for key in keys))
    for title, session in (("Ana, on Monday", monday), ("Ana, on Friday", friday), ("Ben", ben)):
        saved = await sessions.get_session(app_name=APP, user_id=session.user_id, session_id=session.id)
        print(f"{title:<24}" + "".join(f"{'yes' if key in saved.state else '-':<14}" for key in keys))


if __name__ == "__main__":
    asyncio.run(main())
