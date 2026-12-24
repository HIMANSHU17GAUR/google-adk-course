"""Which tables does ADK make in PostgreSQL?

python tables.py
"""

import asyncio
import textwrap

import psycopg

from desk import open_desk, say
from pg import fresh, url

COLUMNS = """
SELECT table_name, string_agg(column_name, ', '
       ORDER BY ordinal_position)
FROM information_schema.columns
WHERE table_schema = 'public'
GROUP BY table_name ORDER BY table_name"""


async def one_chat():
    runner = open_desk("s3")
    await say(runner, "asha", "chat-1", "Please write in Hindi.")
    await say(runner, "asha", "chat-1", "Is a double room free?")
    await runner.session_service.close()


fresh("s3")
asyncio.run(one_chat())
print("One chat: 2 messages, 2 tool calls (stand-in model)")
print("table                  rows  columns")
with psycopg.connect(url("s3")) as db:
    for table, columns in db.execute(COLUMNS).fetchall():
        count = f"SELECT count(*) FROM {table}"
        rows = db.execute(count).fetchone()[0]
        first, *more = textwrap.wrap(columns, 54)
        print(f"{table:22}{rows:5}  {first}")
        for line in more:
            print(" " * 29 + line)
