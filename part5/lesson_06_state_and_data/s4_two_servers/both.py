"""Two servers, one database, two messages in the same chat.

python both.py together | later | lock
"""

import asyncio
import subprocess
import sys
import time

from google.adk.sessions import DatabaseSessionService

from pg import fresh, url

CHAT = {
    "app_name": "staydesk",
    "user_id": "asha",
    "session_id": "chat-1",
}
PAUSE = {"together": 0, "later": 0.4, "lock": 0.4}


async def new_chat():
    chats = DatabaseSessionService(url("s4", "+asyncpg"))
    await chats.create_session(**CHAT)
    await chats.close()


async def lines():
    """What is really in the database?"""
    chats = DatabaseSessionService(url("s4", "+asyncpg"))
    chat = await chats.get_session(**CHAT)
    await chats.close()
    return [
        (e.author, e.content.parts[0].text) for e in chat.events
    ]


def start(way, text):
    server = subprocess.Popen(
        [sys.executable, "server.py", way, "chat-1", text],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    )
    server.stdout.readline()  # it is ready
    return server


def go(server):
    server.stdin.write("go\n")
    server.stdin.flush()


def main(way):
    fresh("s4")
    asyncio.run(new_chat())
    one = start(way, "A double room?")
    two = start(way, "With sea view!")
    go(one)
    time.sleep(PAUSE[way])
    go(two)
    print(
        f"{way}: message 2 comes {PAUSE[way]} s after message 1"
    )
    print("(a stand-in model thinks for 1 second)")
    print("server 1:", one.communicate()[0].strip())
    print("server 2:", two.communicate()[0].strip())
    print("in the database:")
    for author, text in asyncio.run(lines()):
        print(f"  {author:11} {text}")


main(sys.argv[1])
