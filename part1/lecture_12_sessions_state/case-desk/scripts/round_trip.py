"""What do we get back? The same values, in memory and in a file. This needs no model."""

import asyncio
import datetime
from pathlib import Path

from google.adk.events import Event, EventActions

from scripts.helper import APP
from scripts.storage import storage

VALUES = {
    "a number": 1042,
    "a date": datetime.date(2026, 12, 27),
    "a pair": ("Porto", "Leeds"),
    "numbers as keys": {1042: "jacket"},
    "a set": {1042},
    "an open lock": asyncio.Lock(),
}


async def back(place, value):
    sessions = storage(place, "round.db")
    session = await sessions.create_session(app_name=APP, user_id="ana")
    await sessions.append_event(session, Event(author="desk", actions=EventActions(state_delta={"value": value})))
    return repr((await sessions.get_session(app_name=APP, user_id="ana", session_id=session.id)).state["value"])


async def main():
    Path("round.db").unlink(missing_ok=True)
    print(f"{'':<17} {'memory':<34} file")
    for title, value in VALUES.items():
        print(f"{title:<17} {(await back('memory', value))[:32]:<34} {(await back('file', value))[:40]}")


if __name__ == "__main__":
    asyncio.run(main())
