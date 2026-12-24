"""How big is a chat of 200 messages in PostgreSQL?

python size.py
100 questions of a guest, 100 answers of a stand-in model.
"""

import asyncio
from time import perf_counter

import psycopg

from desk import open_desk, say
from pg import fresh, url

CHAT = {
    "app_name": "staydesk",
    "user_id": "asha",
    "session_id": "chat-1",
}
SIZES = """
SELECT count(*), sum(octet_length(event_data::text)),
       pg_table_size('events'), pg_indexes_size('events')
FROM events"""


async def long_chat():
    """Returns the size of the words, and the reading time."""
    runner = open_desk("s3")
    for number in range(100):
        # Every fifth question needs a tool.
        text = "And for one more night?"
        if number % 5 == 0:
            text = "Is a double room at Seaview free?"
        await say(runner, "asha", "chat-1", text)
    start = perf_counter()
    chat = await runner.session_service.get_session(**CHAT)
    seconds = perf_counter() - start
    await runner.session_service.close()
    texts = [
        part.text or ""
        for event in chat.events
        for part in event.content.parts
    ]
    return len("".join(texts)), seconds * 1000


fresh("s3")
seen, ms = asyncio.run(long_chat())
with psycopg.connect(url("s3")) as db:
    rows, inside, table, indexes = db.execute(SIZES).fetchone()
print("One chat: 200 messages, 20 tool calls (stand-in model)")
print(f"rows in the table events        {rows:8}")
print(f"what people wrote and read      {seen / 1000:8.1f} KB")
print(f"the same as events in JSON      {inside / 1000:8.1f} KB")
print(f"table on the disk               {table / 1000:8.1f} KB")
print(f"its two indexes on the disk     {indexes / 1000:8.1f} KB")
print(f"time to read the whole chat     {ms:8.1f} ms")
