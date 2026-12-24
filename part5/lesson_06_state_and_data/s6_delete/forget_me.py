"""Asha writes: please delete everything about me.

python forget_me.py
No model. We delete, and then we search in every table.
"""

import asyncio

import psycopg

from people import APP, fill, where_is
from pg import url

REST = [
    "DELETE FROM user_states WHERE user_id = 'asha'",
    "DELETE FROM tickets WHERE session LIKE '%asha'",
    # The tax office wants the booking. The name can go.
    "UPDATE guests SET name = 'deleted', email = 'deleted'"
    " WHERE id = 1",
]


def show(title):
    print(title)
    found = where_is("asha")
    for table, rows in found.items():
        print(f"   {table:12} {rows} row(s)")
    if not found:
        print("   nothing")


async def main():
    chats = await fill()
    show('1. Before. Where is the word "asha"?')
    listed = await chats.list_sessions(
        app_name=APP, user_id="asha"
    )
    for chat in listed.sessions:
        await chats.delete_session(
            app_name=APP, user_id="asha", session_id=chat.id
        )
    show("2. After ADK's delete_session for all her chats:")
    await chats.close()
    with psycopg.connect(url("s6")) as db:
        for line in REST:
            db.execute(line)
    show("3. After our own three lines of SQL:")


asyncio.run(main())
