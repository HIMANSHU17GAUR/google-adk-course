"""On Cloud SQL, chats and bookings live in ONE database.
What can StayDesk still say when this database is gone?

python one_database.py ../final
"""

import asyncio

from guests import ASKS, guest
from start import break_parts

import chats  # noqa: E402, start.py has opened the folder
from google.adk.sessions import DatabaseSessionService

NOWHERE = "sqlite+aiosqlite:////gone/chats.db"


async def main():
    break_parts("database")
    print("stand-in model; the chats are in the same database")
    for name, text in ASKS.items():
        print(f"{name:<11}{(await guest(text))[0]}")


gone = DatabaseSessionService(NOWHERE)
chats.service = chats.runner.session_service = gone
asyncio.run(main())
