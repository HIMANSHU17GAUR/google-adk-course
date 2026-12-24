"""Starts the page and the agent. Twelve guests ask a price.

While the last guest asks, somebody locks a table for 2.6 s.
python guests.py            python guests.py off  (no header)
"""

import asyncio
import os
import shutil
import subprocess
import sys
import time

import httpx
import psycopg
from desk import DB
from seeing import FOLDER

HEADER = sys.argv[1] if len(sys.argv) > 1 else "on"
NAMES = (
    "ravi lena omar mina arun priya kavya rahul anita sunil neha"
)
HOTEL = """DROP TABLE IF EXISTS stock;
CREATE TABLE stock
  (room_type text, night text, free int, price int);
INSERT INTO stock VALUES ('garden-double', '2027-01-08', 4, 4200),
  ('garden-double', '2027-01-09', 2, 4200);"""


def start(name, port):
    how = [sys.executable, "-m", "uvicorn", f"{name}:app"]
    how += ["--port", str(port), "--log-level", "warning"]
    env = {**os.environ, "HEADER": HEADER}
    return subprocess.Popen(how, env=env)


async def ready(web, port):
    for _ in range(100):
        try:
            await web.get(f"http://127.0.0.1:{port}/health")
            return
        except httpx.ConnectError:
            await asyncio.sleep(0.2)
    raise SystemExit(f"nobody answers on port {port}")


async def ask(web, name):
    said = {"guest": f"{name}@example.com", "text": "A room?"}
    begin = time.perf_counter()
    got = await web.post("http://127.0.0.1:55831/say", json=said)
    return name, time.perf_counter() - begin, got.json()


async def main():
    async with httpx.AsyncClient(timeout=30) as web:
        await asyncio.gather(ready(web, 55831), ready(web, 55832))
        all_ok = [ask(web, name) for name in NAMES.split()]
        ends = await asyncio.gather(*all_ok)
        async with await psycopg.AsyncConnection.connect(
            DB
        ) as job:
            await job.execute("LOCK TABLE stock")  # an evil job
            asha = asyncio.create_task(ask(web, "asha"))
            await asyncio.sleep(2.6)
        ends.append(await asha)
    print("stand-in model; two processes and PostgreSQL")
    for name, seconds, got in ends[-4:]:
        ref = got["reference"]
        print(
            f"{name:<6}{seconds:5.1f} s   {got['text']:<20}{ref}"
        )
    print("the header that the agent got for asha:")
    print(" ", ends[-1][2]["header"])


if __name__ == "__main__":
    shutil.rmtree(FOLDER, ignore_errors=True)
    with psycopg.connect(DB) as db:
        db.execute(HOTEL)
    both = [start("page", 55831), start("agent", 55832)]
    try:
        asyncio.run(main())
    finally:
        for process in both:
            process.terminate()
            process.wait()
