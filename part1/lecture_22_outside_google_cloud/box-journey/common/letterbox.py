"""A letterbox between two places. The building with the warehouse has no open door.
Our agent puts a letter in. A small helper inside of the building fetches it, and brings the answer."""

import asyncio
import os

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

TABLE = """CREATE TABLE IF NOT EXISTS letters
(id SERIAL PRIMARY KEY, job TEXT, words TEXT, answer TEXT, written TIMESTAMP DEFAULT now(), taken TIMESTAMP)"""
WRITE = "INSERT INTO letters (job, words) VALUES (:job, :words) RETURNING id"
TAKE = """UPDATE letters SET taken = now() WHERE id =
(SELECT id FROM letters WHERE taken IS NULL AND written > now() - interval '30 seconds'
 ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED) RETURNING id, job, words"""

engine = create_async_engine(os.getenv("LETTERBOX", "postgresql+asyncpg://postgres:practice@localhost:5433/postgres"))


async def run(sql, **values):
    async with engine.begin() as db:
        r = await db.execute(text(sql), values)
        return r.mappings().first() if r.returns_rows else None


async def ask(job: str, words: str, seconds: float = 8) -> str | None:
    """Writes a letter and waits for the answer, but not forever."""
    letter = await run(WRITE, job=job, words=words)
    for _ in range(int(seconds * 5)):
        await asyncio.sleep(0.2)
        if (row := await run("SELECT answer FROM letters WHERE id = :id", id=letter["id"]))["answer"]:
            return row["answer"]


async def shelf(thing: str) -> dict:
    """How many pieces of a thing are on the shelf in the warehouse? For example 'coffee grinder'."""
    try:
        answer = await ask("shelf", thing)
    except OSError:
        return {"error": "The letterbox is closed at the moment."}
    return {"answer": answer} if answer else {"error": "Nobody in the warehouse has answered. Please try later."}
