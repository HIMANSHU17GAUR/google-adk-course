"""New in version 2: a name label for the key card of the room."""

from google.adk import Workflow
from staydesk.booking import (
    Wish,
    ask_guest,
    decide,
    finish,
    quote,
)
from staydesk.booking import book as old_book
from staydesk.booking import booking as old_booking

LETTERS = "ascii"  # the old printer knows only A to Z


def book(ctx):
    """Can you see the hidden error? All our tests were green."""
    name = ctx.state["wish"]["name"]
    label = name.upper().encode(LETTERS)
    done = old_book(ctx)
    done["label"] = label.decode(LETTERS)
    return done


booking = Workflow(
    name="booking",
    description=old_booking.description,
    input_schema=Wish,
    edges=[
        ("START", quote, {"ask": ask_guest, "stop": finish}),
        (ask_guest, decide, {"book": book, "stop": finish}),
    ],
)
