"""app:, user:, temp: and no prefix. Who can see which note?

python who_sees.py
"""

import asyncio
import os
import subprocess
import sys

from desk import NOTES, chats, same_answer, say


async def look(user, chat_id):
    """Opens this chat, or starts it. Which notes are there?"""
    names = {"app_name": "staydesk", "user_id": user}
    names["session_id"] = chat_id
    chat = await chats.get_session(**names)
    chat = chat or await chats.create_session(**names)
    return marks(chat.state)


def marks(state):
    return "".join(
        f"{'yes' if key in state else '-':15}" for key in NOTES
    )


def new_server():
    """The same look, in a new process."""
    command = [sys.executable, "who_sees.py", "look"]
    return subprocess.check_output(command, text=True).strip()


async def main():
    await say("asha", "chat-1", "Hello")
    rows = {
        "same answer, after the tool": marks(same_answer),
        "Asha, her next message": await look("asha", "chat-1"),
        "Asha, a second chat": await look("asha", "chat-2"),
        "Ravi, another guest": await look("ravi", "chat-3"),
        "new server, Asha, chat 1": new_server(),
    }
    print(
        "One tool wrote 4 notes (stand-in model). Who sees them?"
    )
    print(
        " " * 28 + "".join(f"{key:15}" for key in NOTES).rstrip()
    )
    for who, seen in rows.items():
        print(f"{who:28}{seen.rstrip()}")


if __name__ == "__main__":
    if len(sys.argv) == 2:
        print(asyncio.run(look("asha", "chat-1")))
    else:
        if os.path.exists("chats.db"):
            os.remove("chats.db")
        asyncio.run(main())
