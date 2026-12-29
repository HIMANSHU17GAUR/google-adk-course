"""Ana writes: please delete everything about me. Is one command enough?"""

import asyncio
import sqlite3
from pathlib import Path

from agents.case_desk.agent import root_agent
from scripts.helper import APP, Chat
from scripts.storage import storage

FILE = "forget.db"


def count(title):
    with sqlite3.connect(FILE) as db:
        rows = {table: db.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
                for table in ("sessions", "events", "user_states")}
        left = db.execute("SELECT state FROM user_states").fetchall()
    print(f"{title:<28}", rows, left)


async def main():
    Path(FILE).unlink(missing_ok=True)
    sessions = storage("file", FILE)
    for sentence in ("I am Ana. The zip of my jacket is broken, order 1042.", "Hi, where is my backpack? Order 1045."):
        await Chat(root_agent, sessions).say(sentence)
    count("two conversations of Ana")

    for session in (await sessions.list_sessions(app_name=APP, user_id="ana")).sessions:
        await sessions.delete_session(app_name=APP, user_id="ana", session_id=session.id)
    count("all conversations deleted")

    with sqlite3.connect(FILE) as db:
        db.execute("DELETE FROM user_states WHERE app_name = ? AND user_id = ?", (APP, "ana"))
    count("and her own facts, too")


if __name__ == "__main__":
    asyncio.run(main())
