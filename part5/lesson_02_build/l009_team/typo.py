"""One wrong letter in a route. What does the guest see? No Gemini."""
import asyncio
import logging
import sys

from desk import talk
from google.adk import Event, Workflow
from google.genai import types
from stand_in import WISH, StandIn
from staydesk.agent import root_agent
from staydesk.booking import Wish, ask_guest, book, finish, quote
from staydesk.hotel_db import connect, create


def decide(node_input: str):
    return Event(route="bok")            # the mistake: not "book"


broken = Workflow(name="booking", input_schema=Wish, edges=[
    ("START", quote, {"ask": ask_guest, "stop": finish}),
    (ask_guest, decide, {"book": book, "stop": finish}),
])


def show(who, text):
    print(f"{who:<9}{text}")


if __name__ == "__main__":
    # we want to see only one warning of ADK: the one about the route
    logging.basicConfig(format="%(levelname)s %(message)s",
                        stream=sys.stdout)
    logging.getLogger("google_adk.google.adk.workflow._graph").setLevel(
        logging.WARNING)

    create("try.db").close()
    model = StandIn(answers=[
        types.Part.from_function_call(name="booking", args=WISH),
        types.Part(text="Your room is booked.")])
    front = root_agent.clone(update={"model": model, "tools": [broken]})
    asyncio.run(talk(front, ["Please book it", "Yes"], show))
    with connect("try.db") as db:
        count = db.execute("SELECT COUNT(*) FROM bookings").fetchone()[0]
    print("bookings", count)
