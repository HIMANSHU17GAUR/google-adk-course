"""Deletes every chat that nobody has used for 30 days.

python too_old.py
No model. The four chats are 45, 31, 2 and 1 days old.
"""

import asyncio
import time

from people import APP, DAY, fill

DAYS = 30


async def delete_old_chats(chats, days):
    """The nightly job. It uses only ADK's own methods."""
    limit = time.time() - days * DAY
    listed = await chats.list_sessions(app_name=APP)
    for chat in listed.sessions:  # the oldest comes first
        if chat.last_update_time >= limit:
            break
        age = (time.time() - chat.last_update_time) / DAY
        print(f"delete {chat.id}: quiet for {age:.0f} days")
        await chats.delete_session(
            app_name=APP, user_id=chat.user_id, session_id=chat.id
        )


async def main():
    chats = await fill()
    await delete_old_chats(chats, DAYS)
    listed = await chats.list_sessions(app_name=APP)
    print("left:", ", ".join(chat.id for chat in listed.sessions))
    await chats.close()


if __name__ == "__main__":
    asyncio.run(main())
