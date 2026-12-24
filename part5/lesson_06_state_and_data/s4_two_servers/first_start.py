"""Four servers, one empty database. Who makes the tables?

python first_start.py
No model. Ten rounds, each with a new database.
"""

import asyncio
import logging
from collections import Counter

from google.adk.sessions import DatabaseSessionService

from pg import fresh, url

logging.getLogger("google_adk").setLevel("CRITICAL")


async def one_server():
    """The same thing that ADK does before the first chat."""
    chats = DatabaseSessionService(url("s4first", "+asyncpg"))
    try:
        await chats.prepare_tables()
        return "ok"
    except Exception as problem:
        text = str(problem.__cause__ or problem)
        text = text.split("Error'>: ")[-1]
        return text.split("\n")[0].split(' "')[0]
    finally:
        await chats.close()


async def rounds(prepare_first):
    ends = Counter()
    for _ in range(10):
        fresh("s4first")
        if prepare_first:
            # One small job, before the servers.
            await one_server()
        servers = [one_server() for _ in range(4)]
        ends.update(await asyncio.gather(*servers))
    return ends


async def main():
    print("4 session services start together, 10 times")
    for prepare_first in (False, True):
        made = "before" if prepare_first else "by the servers"
        print("The tables are made", made)
        ends = await rounds(prepare_first)
        for text, count in ends.most_common():
            print(f"{count:4} of 40 starts: {text}")


asyncio.run(main())
