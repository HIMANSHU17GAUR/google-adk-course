"""The same event twice: as a bad log line, and as a good one."""

import asyncio
import io
import json
import logging

import as_json
import desk
from logbook import Logbook
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider

trace.set_tracer_provider(TracerProvider())
desk.model.speed = 20


async def check_rooms(room_type: str, arrive: str, leave: str):
    """Free rooms and the price for a stay."""
    await asyncio.sleep(0.5)  # it waits for the database
    try:
        raise TimeoutError("the database does not answer")
    except TimeoutError as error:  # the bad way to write it down
        bad.append(f"ERROR: rooms failed for Asha :( {error}")
        raise


if __name__ == "__main__":
    bad, good = [], io.StringIO()
    as_json.start(good)
    logging.getLogger("google_adk").setLevel(logging.CRITICAL)
    desk.front_desk.tools = [check_rooms]
    try:
        asyncio.run(desk.ask("A double room, please", Logbook()))
    except TimeoutError:
        pass
    print("stand-in model; a tool fails. The bad line:")
    print(" ", bad[0])
    print("the good line (here with one fact on each row):")
    for key, value in json.loads(
        good.getvalue().splitlines()[0]
    ).items():
        if isinstance(value, str) and len(value) > 46:
            value = value[:32] + "..."
        print(f"  {key:<31}{value}")
